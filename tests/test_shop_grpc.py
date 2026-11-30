"""End-to-end gRPC and FastAPI Gateway QA tests for MODUL // 01 shop."""

from __future__ import annotations

import sys
from concurrent import futures
from pathlib import Path

import grpc
import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "generated"))
sys.path.insert(0, str(ROOT / "backend"))

import gateway
import payment_server
import shop_pb2
import shop_pb2_grpc
import shop_server
from db import seed_products
from seed_data import PRODUCTS


@pytest.fixture()
def grpc_env(tmp_path: Path):
    db_file = tmp_path / "test_shop.db"
    seed_products(PRODUCTS, db_path=db_file)

    shop_srv = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    pay_srv = grpc.server(futures.ThreadPoolExecutor(max_workers=4))

    shop_port = shop_srv.add_insecure_port("127.0.0.1:0")
    pay_port = pay_srv.add_insecure_port("127.0.0.1:0")

    shop_target = f"127.0.0.1:{shop_port}"
    pay_target = f"127.0.0.1:{pay_port}"

    shop_pb2_grpc.add_CatalogServiceServicer_to_server(shop_server.CatalogServicer(db_path=db_file), shop_srv)
    shop_pb2_grpc.add_CartServiceServicer_to_server(shop_server.CartServicer(db_path=db_file), shop_srv)
    shop_pb2_grpc.add_OrderServiceServicer_to_server(
        shop_server.OrderServicer(payment_target=pay_target, db_path=db_file), shop_srv
    )
    shop_pb2_grpc.add_PaymentServiceServicer_to_server(
        payment_server.PaymentServicer(shop_target=shop_target, db_path=db_file), pay_srv
    )

    shop_srv.start()
    pay_srv.start()

    gateway.SHOP_GRPC_TARGET = shop_target
    gateway.PAYMENT_GRPC_TARGET = pay_target

    try:
        yield shop_target, pay_target
    finally:
        pay_srv.stop(0)
        shop_srv.stop(0)


def test_catalog_has_25_items_and_filters(grpc_env):
    shop_target, _ = grpc_env
    with grpc.insecure_channel(shop_target) as ch:
        stub = shop_pb2_grpc.CatalogServiceStub(ch)
        all_resp = stub.ListProducts(shop_pb2.ListProductsRequest())
        assert all_resp.total == 25
        assert len(all_resp.products) == 25

        kb_resp = stub.ListProducts(shop_pb2.ListProductsRequest(category="keyboards"))
        assert kb_resp.total == 5

        search_resp = stub.ListProducts(shop_pb2.ListProductsRequest(search="GaN"))
        assert search_resp.total >= 1
        assert any("GAN-140" in p.name for p in search_resp.products)


def test_cart_order_and_payment_scenarios_via_gateway(grpc_env):
    client = TestClient(gateway.app)
    headers = {"X-Session-Id": "qa-sess-1"}

    # Health
    h = client.get("/api/health")
    assert h.status_code == 200
    assert h.json()["grpc"]["categories_count"] == 5

    # Add items to cart
    r = client.post("/api/cart/items", json={"product_id": "kb-01", "quantity": 1}, headers=headers)
    assert r.status_code == 200
    assert r.json()["total_items"] == 1

    # Create order -> creates PaymentIntent over gRPC
    ord_resp = client.post(
        "/api/orders",
        json={
            "customer_name": "Test User",
            "customer_email": "test@modul.tech",
            "shipping_address": "Test st, 1",
            "delivery_method": "courier",
        },
        headers=headers,
    )
    assert ord_resp.status_code == 200
    order = ord_resp.json()
    assert order["status"] == "AWAITING_PAYMENT"
    assert order["shipping_rub"] == 0  # >= 15000 RUB free shipping
    pi_id = order["payment_intent_id"]

    # 1) Insufficient funds (0002)
    fail_resp = client.post(
        f"/api/payments/{pi_id}/confirm",
        json={"card_number": "4000 0000 0000 0002", "expiry": "12/28", "cvc": "111"},
    )
    assert fail_resp.status_code == 200
    assert fail_resp.json()["intent"]["status"] == "FAILED"
    assert client.get(f"/api/orders/{order['id']}").json()["status"] == "PAYMENT_FAILED"

    # 2) 3-D Secure challenge (0001) -> requires_3ds -> confirm with 1234
    tds_resp = client.post(
        f"/api/payments/{pi_id}/confirm",
        json={"card_number": "4000 0000 0000 0001", "expiry": "12/28", "cvc": "111"},
    )
    assert tds_resp.status_code == 200
    assert tds_resp.json()["requires_3ds"] is True

    ok_resp = client.post(
        f"/api/payments/{pi_id}/confirm",
        json={"card_number": "4000 0000 0000 0001", "expiry": "12/28", "cvc": "111", "three_ds_code": "1234"},
    )
    assert ok_resp.status_code == 200
    assert ok_resp.json()["intent"]["status"] == "SUCCEEDED"
    assert ok_resp.json()["receipt_number"].startswith("RCP-")
    assert client.get(f"/api/orders/{order['id']}").json()["status"] == "PAID"
