"""FastAPI BFF Gateway translating HTTP/JSON requests into gRPC calls."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path
from typing import Any

import grpc
from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from google.protobuf.json_format import MessageToDict
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "generated"))

import shop_pb2
import shop_pb2_grpc

SHOP_GRPC_TARGET = os.getenv("SHOP_GRPC_TARGET", "127.0.0.1:50051")
PAYMENT_GRPC_TARGET = os.getenv("PAYMENT_GRPC_TARGET", "127.0.0.1:50052")

app = FastAPI(title="MODUL // 01 gRPC Storefront Gateway", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _pb_dict(msg) -> dict[str, Any]:
    return MessageToDict(
        msg,
        preserving_proto_field_name=True,
        always_print_fields_with_no_presence=True,
    )


def _rpc_error_to_http(exc: grpc.RpcError) -> HTTPException:
    code = exc.code()
    detail = exc.details() or str(code)
    if code == grpc.StatusCode.NOT_FOUND:
        return HTTPException(status_code=404, detail=detail)
    if code in (grpc.StatusCode.INVALID_ARGUMENT, grpc.StatusCode.FAILED_PRECONDITION):
        return HTTPException(status_code=400, detail=detail)
    return HTTPException(status_code=502, detail=f"gRPC error ({code.name}): {detail}")


class AddCartBody(BaseModel):
    product_id: str
    quantity: int = 1


class UpdateCartBody(BaseModel):
    quantity: int


class CreateOrderBody(BaseModel):
    customer_name: str
    customer_email: str
    shipping_address: str = ""
    delivery_method: str = "courier"


class ConfirmPaymentBody(BaseModel):
    card_number: str
    expiry: str
    cvc: str
    cardholder: str = "CARDHOLDER"
    three_ds_code: str = ""


@app.get("/api/health")
async def health():
    t0 = time.perf_counter()
    try:
        async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
            stub = shop_pb2_grpc.CatalogServiceStub(ch)
            cats = await stub.ListCategories(shop_pb2.Empty(), timeout=2.0)
        shop_ms = round((time.perf_counter() - t0) * 1000, 2)
        return {
            "status": "ok",
            "grpc": {
                "shop_service": SHOP_GRPC_TARGET,
                "payment_service": PAYMENT_GRPC_TARGET,
                "categories_count": len(cats.categories),
                "latency_ms": shop_ms,
            },
        }
    except grpc.RpcError as exc:
        raise _rpc_error_to_http(exc)


@app.get("/api/categories")
async def list_categories():
    async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.CatalogServiceStub(ch)
        try:
            resp = await stub.ListCategories(shop_pb2.Empty(), timeout=3.0)
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.get("/api/products")
async def list_products(
    category: str = Query(default="all"),
    search: str = Query(default=""),
    sort_by: str = Query(default="default"),
):
    async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.CatalogServiceStub(ch)
        try:
            t0 = time.perf_counter()
            resp = await stub.ListProducts(
                shop_pb2.ListProductsRequest(category=category, search=search, sort_by=sort_by),
                timeout=3.0,
            )
            data = _pb_dict(resp)
            data["grpc_ms"] = round((time.perf_counter() - t0) * 1000, 2)
            return data
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.get("/api/products/{product_id}")
async def get_product(product_id: str):
    async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.CatalogServiceStub(ch)
        try:
            resp = await stub.GetProduct(shop_pb2.GetProductRequest(id=product_id), timeout=3.0)
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.get("/api/cart")
async def get_cart(x_session_id: str = Header(default="demo-session")):
    async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.CartServiceStub(ch)
        try:
            resp = await stub.GetCart(shop_pb2.CartRequest(session_id=x_session_id), timeout=3.0)
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.post("/api/cart/items")
async def add_to_cart(body: AddCartBody, x_session_id: str = Header(default="demo-session")):
    async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.CartServiceStub(ch)
        try:
            resp = await stub.AddToCart(
                shop_pb2.AddToCartRequest(
                    session_id=x_session_id,
                    product_id=body.product_id,
                    quantity=body.quantity,
                ),
                timeout=3.0,
            )
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.patch("/api/cart/items/{product_id}")
async def update_cart_item(
    product_id: str,
    body: UpdateCartBody,
    x_session_id: str = Header(default="demo-session"),
):
    async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.CartServiceStub(ch)
        try:
            resp = await stub.UpdateCartItem(
                shop_pb2.UpdateCartItemRequest(
                    session_id=x_session_id,
                    product_id=product_id,
                    quantity=body.quantity,
                ),
                timeout=3.0,
            )
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.delete("/api/cart/items/{product_id}")
async def remove_cart_item(product_id: str, x_session_id: str = Header(default="demo-session")):
    async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.CartServiceStub(ch)
        try:
            resp = await stub.RemoveFromCart(
                shop_pb2.RemoveFromCartRequest(session_id=x_session_id, product_id=product_id),
                timeout=3.0,
            )
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.post("/api/orders")
async def create_order(body: CreateOrderBody, x_session_id: str = Header(default="demo-session")):
    async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.OrderServiceStub(ch)
        try:
            resp = await stub.CreateOrder(
                shop_pb2.CreateOrderRequest(
                    session_id=x_session_id,
                    customer_name=body.customer_name,
                    customer_email=body.customer_email,
                    shipping_address=body.shipping_address,
                    delivery_method=body.delivery_method,
                ),
                timeout=5.0,
            )
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.get("/api/orders")
async def list_orders(x_session_id: str = Header(default="demo-session")):
    async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.OrderServiceStub(ch)
        try:
            resp = await stub.ListOrders(
                shop_pb2.ListOrdersRequest(session_id=x_session_id),
                timeout=3.0,
            )
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.get("/api/orders/{order_id}")
async def get_order(order_id: str):
    async with grpc.aio.insecure_channel(SHOP_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.OrderServiceStub(ch)
        try:
            resp = await stub.GetOrder(shop_pb2.GetOrderRequest(order_id=order_id), timeout=3.0)
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.get("/api/payments/{payment_intent_id}")
async def get_payment_intent(payment_intent_id: str):
    async with grpc.aio.insecure_channel(PAYMENT_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.PaymentServiceStub(ch)
        try:
            resp = await stub.GetPaymentIntent(
                shop_pb2.GetPaymentIntentRequest(payment_intent_id=payment_intent_id),
                timeout=3.0,
            )
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


@app.post("/api/payments/{payment_intent_id}/confirm")
async def confirm_payment(payment_intent_id: str, body: ConfirmPaymentBody):
    async with grpc.aio.insecure_channel(PAYMENT_GRPC_TARGET) as ch:
        stub = shop_pb2_grpc.PaymentServiceStub(ch)
        try:
            resp = await stub.ConfirmPayment(
                shop_pb2.ConfirmPaymentRequest(
                    payment_intent_id=payment_intent_id,
                    card_number=body.card_number,
                    expiry=body.expiry,
                    cvc=body.cvc,
                    cardholder=body.cardholder,
                    three_ds_code=body.three_ds_code,
                ),
                timeout=5.0,
            )
            return _pb_dict(resp)
        except grpc.RpcError as exc:
            raise _rpc_error_to_http(exc)


DIST_DIR = ROOT / "frontend" / "dist"
PUBLIC_IMAGES = ROOT / "frontend" / "public" / "images"

if PUBLIC_IMAGES.exists():
    app.mount("/images", StaticFiles(directory=str(PUBLIC_IMAGES)), name="images")

if DIST_DIR.exists():
    assets_dir = DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    async def spa_fallback(full_path: str):
        candidate = DIST_DIR / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(DIST_DIR / "index.html")
