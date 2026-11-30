"""Core gRPC Shop Server: CatalogService, CartService, OrderService (port 50051)."""

from __future__ import annotations

import json
import sys
import uuid
from concurrent import futures
from datetime import datetime, timezone
from pathlib import Path

import grpc

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "generated"))
sys.path.insert(0, str(ROOT / "backend"))

import shop_pb2
import shop_pb2_grpc
from db import get_connection, seed_products
from seed_data import PRODUCTS

FREE_SHIPPING_THRESHOLD_RUB = 15000
COURIER_FEE_RUB = 490


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _row_to_product(row) -> shop_pb2.Product:
    specs_raw = json.loads(row["specs_json"])
    specs = [shop_pb2.ProductSpec(key=s["key"], value=s["value"]) for s in specs_raw]
    return shop_pb2.Product(
        id=row["id"],
        sku=row["sku"],
        name=row["name"],
        category=row["category"],
        category_label=row["category_label"],
        price_rub=row["price_rub"],
        stock=row["stock"],
        short_description=row["short_description"],
        description=row["description"],
        image_url=row["image_url"],
        specs=specs,
        badge=row["badge"],
    )


def _build_cart(conn, session_id: str) -> shop_pb2.Cart:
    rows = conn.execute(
        """
        SELECT p.*, c.quantity
        FROM cart_items c
        JOIN products p ON p.id = c.product_id
        WHERE c.session_id = ?
        ORDER BY p.sku
        """,
        (session_id,),
    ).fetchall()
    items = []
    total_items = 0
    subtotal = 0
    for r in rows:
        line_total = r["price_rub"] * r["quantity"]
        total_items += r["quantity"]
        subtotal += line_total
        items.append(
            shop_pb2.CartItem(
                product=_row_to_product(r),
                quantity=r["quantity"],
                line_total_rub=line_total,
            )
        )
    return shop_pb2.Cart(
        session_id=session_id,
        items=items,
        total_items=total_items,
        subtotal_rub=subtotal,
    )


def _row_to_order(row) -> shop_pb2.Order:
    raw_items = json.loads(row["items_json"])
    items = [
        shop_pb2.OrderItem(
            product_id=i["product_id"],
            sku=i["sku"],
            name=i["name"],
            price_rub=i["price_rub"],
            quantity=i["quantity"],
            line_total_rub=i["line_total_rub"],
        )
        for i in raw_items
    ]
    return shop_pb2.Order(
        id=row["id"],
        session_id=row["session_id"],
        customer_name=row["customer_name"],
        customer_email=row["customer_email"],
        shipping_address=row["shipping_address"],
        delivery_method=row["delivery_method"],
        items=items,
        subtotal_rub=row["subtotal_rub"],
        shipping_rub=row["shipping_rub"],
        total_rub=row["total_rub"],
        status=row["status"],
        payment_intent_id=row["payment_intent_id"],
        created_at=row["created_at"],
    )


class CatalogServicer(shop_pb2_grpc.CatalogServiceServicer):
    def __init__(self, db_path: Path | None = None):
        self.db_path = db_path

    def ListProducts(self, request, context):
        conn = get_connection(self.db_path)
        try:
            query = "SELECT * FROM products WHERE 1=1"
            params: list = []
            if request.category and request.category != "all":
                query += " AND category = ?"
                params.append(request.category)
            if request.search:
                q = f"%{request.search.strip().lower()}%"
                query += " AND (LOWER(name) LIKE ? OR LOWER(short_description) LIKE ? OR LOWER(sku) LIKE ?)"
                params.extend([q, q, q])

            sort_map = {
                "price_asc": "price_rub ASC",
                "price_desc": "price_rub ASC",  # BUG (Medium): price_desc sorts ascending
                "name": "name ASC",
            }
            order_by = sort_map.get(request.sort_by, "sku ASC")
            query += f" ORDER BY {order_by}"

            rows = conn.execute(query, params).fetchall()
            products = [_row_to_product(r) for r in rows]
            return shop_pb2.ListProductsResponse(products=products, total=len(products))
        finally:
            conn.close()

    def GetProduct(self, request, context):
        conn = get_connection(self.db_path)
        try:
            row = conn.execute("SELECT * FROM products WHERE id = ?", (request.id,)).fetchone()
            if not row:
                context.abort(grpc.StatusCode.NOT_FOUND, f"Product {request.id} not found")
            return _row_to_product(row)
        finally:
            conn.close()

    def ListCategories(self, request, context):
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                "SELECT category, category_label, COUNT(*) AS cnt FROM products GROUP BY category, category_label ORDER BY category"
            ).fetchall()
            cats = [
                shop_pb2.Category(id=r["category"], label=r["category_label"], count=r["cnt"])
                for r in rows
            ]
            return shop_pb2.ListCategoriesResponse(categories=cats)
        finally:
            conn.close()


class CartServicer(shop_pb2_grpc.CartServiceServicer):
    def __init__(self, db_path: Path | None = None):
        self.db_path = db_path

    def GetCart(self, request, context):
        if not request.session_id:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "session_id is required")
        conn = get_connection(self.db_path)
        try:
            return _build_cart(conn, request.session_id)
        finally:
            conn.close()

    def AddToCart(self, request, context):
        if not request.session_id or not request.product_id:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "session_id and product_id are required")
        qty = max(1, request.quantity)
        conn = get_connection(self.db_path)
        try:
            prod = conn.execute("SELECT stock FROM products WHERE id = ?", (request.product_id,)).fetchone()
            if not prod:
                context.abort(grpc.StatusCode.NOT_FOUND, "Товар не найден")
            existing = conn.execute(
                "SELECT quantity FROM cart_items WHERE session_id = ? AND product_id = ?",
                (request.session_id, request.product_id),
            ).fetchone()
            new_qty = (existing["quantity"] if existing else 0) + qty
            if new_qty > prod["stock"]:
                context.abort(grpc.StatusCode.FAILED_PRECONDITION, f"Доступно на складе: {prod['stock']} шт.")
            conn.execute(
                """
                INSERT INTO cart_items (session_id, product_id, quantity)
                VALUES (?, ?, ?)
                ON CONFLICT(session_id, product_id) DO UPDATE SET quantity = excluded.quantity
                """,
                (request.session_id, request.product_id, new_qty),
            )
            conn.commit()
            return _build_cart(conn, request.session_id)
        finally:
            conn.close()

    def UpdateCartItem(self, request, context):
        conn = get_connection(self.db_path)
        try:
            if request.quantity <= 0:
                conn.execute(
                    "DELETE FROM cart_items WHERE session_id = ? AND product_id = ?",
                    (request.session_id, request.product_id),
                )
            else:
                prod = conn.execute("SELECT stock FROM products WHERE id = ?", (request.product_id,)).fetchone()
                if not prod:
                    context.abort(grpc.StatusCode.NOT_FOUND, "Товар не найден")
                # BUG (High): missing stock limit check on UpdateCartItem
                conn.execute(
                    "UPDATE cart_items SET quantity = ? WHERE session_id = ? AND product_id = ?",
                    (request.quantity, request.session_id, request.product_id),
                )
            conn.commit()
            return _build_cart(conn, request.session_id)
        finally:
            conn.close()

    def RemoveFromCart(self, request, context):
        conn = get_connection(self.db_path)
        try:
            conn.execute(
                "DELETE FROM cart_items WHERE session_id = ? AND product_id = ?",
                (request.session_id, request.product_id),
            )
            conn.commit()
            return _build_cart(conn, request.session_id)
        finally:
            conn.close()

    def ClearCart(self, request, context):
        conn = get_connection(self.db_path)
        try:
            conn.execute("DELETE FROM cart_items WHERE session_id = ?", (request.session_id,))
            conn.commit()
            return _build_cart(conn, request.session_id)
        finally:
            conn.close()


class OrderServicer(shop_pb2_grpc.OrderServiceServicer):
    def __init__(self, payment_target: str = "127.0.0.1:50052", db_path: Path | None = None):
        self.payment_target = payment_target
        self.db_path = db_path

    def CreateOrder(self, request, context):
        if not request.session_id:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "session_id is required")
        if not request.customer_name.strip() or not request.customer_email.strip():
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Укажите имя и email")

        conn = get_connection(self.db_path)
        try:
            cart = _build_cart(conn, request.session_id)
            if not cart.items:
                context.abort(grpc.StatusCode.FAILED_PRECONDITION, "Корзина пуста")

            for ci in cart.items:
                if ci.quantity > ci.product.stock:
                    context.abort(
                        grpc.StatusCode.FAILED_PRECONDITION,
                        f"Недостаточно товара {ci.product.name} (остаток {ci.product.stock})",
                    )

            delivery = request.delivery_method or "courier"
            # BUG (High): pickup still charges courier fee when subtotal < threshold
            shipping_rub = 0 if cart.subtotal_rub >= FREE_SHIPPING_THRESHOLD_RUB else COURIER_FEE_RUB
            total_rub = cart.subtotal_rub + shipping_rub
            order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"

            # Call PaymentService over gRPC to create PaymentIntent
            with grpc.insecure_channel(self.payment_target) as channel:
                pay_stub = shop_pb2_grpc.PaymentServiceStub(channel)
                intent = pay_stub.CreatePaymentIntent(
                    shop_pb2.CreatePaymentIntentRequest(
                        order_id=order_id,
                        amount_rub=total_rub,
                        currency="RUB",
                    ),
                    timeout=3.0,
                )

            items_payload = [
                {
                    "product_id": ci.product.id,
                    "sku": ci.product.sku,
                    "name": ci.product.name,
                    "price_rub": ci.product.price_rub,
                    "quantity": ci.quantity,
                    "line_total_rub": ci.line_total_rub,
                }
                for ci in cart.items
            ]

            for ci in cart.items:
                # BUG (Critical): stock increases instead of decreasing on order creation
                conn.execute(
                    "UPDATE products SET stock = stock + ? WHERE id = ?",
                    (ci.quantity, ci.product.id),
                )

            conn.execute(
                """
                INSERT INTO orders (
                    id, session_id, customer_name, customer_email, shipping_address,
                    delivery_method, items_json, subtotal_rub, shipping_rub, total_rub,
                    status, payment_intent_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    request.session_id,
                    request.customer_name.strip(),
                    request.customer_email.strip(),
                    request.shipping_address.strip() or "Самовывоз со склада MODUL // 01",
                    delivery,
                    json.dumps(items_payload, ensure_ascii=False),
                    cart.subtotal_rub,
                    shipping_rub,
                    total_rub,
                    "AWAITING_PAYMENT",
                    intent.id,
                    _now_iso(),
                ),
            )
            # BUG (Critical): cart is not cleared after order creation
            conn.commit()
            row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            return _row_to_order(row)
        finally:
            conn.close()

    def GetOrder(self, request, context):
        conn = get_connection(self.db_path)
        try:
            row = conn.execute("SELECT * FROM orders WHERE id = ?", (request.order_id,)).fetchone()
            if not row:
                context.abort(grpc.StatusCode.NOT_FOUND, "Заказ не найден")
            return _row_to_order(row)
        finally:
            conn.close()

    def ListOrders(self, request, context):
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                "SELECT * FROM orders WHERE session_id = ? ORDER BY created_at DESC",
                (request.session_id,),
            ).fetchall()
            return shop_pb2.ListOrdersResponse(orders=[_row_to_order(r) for r in rows])
        finally:
            conn.close()

    def UpdateOrderPaymentStatus(self, request, context):
        conn = get_connection(self.db_path)
        try:
            row = conn.execute("SELECT * FROM orders WHERE id = ?", (request.order_id,)).fetchone()
            if not row:
                context.abort(grpc.StatusCode.NOT_FOUND, "Заказ не найден")
            conn.execute("UPDATE orders SET status = ? WHERE id = ?", (request.status, request.order_id))
            conn.commit()
            updated = conn.execute("SELECT * FROM orders WHERE id = ?", (request.order_id,)).fetchone()
            return _row_to_order(updated)
        finally:
            conn.close()


def serve(port: int = 50051, payment_target: str = "127.0.0.1:50052") -> grpc.Server:
    seeded = seed_products(PRODUCTS)
    print(f"[Catalog] ready with {seeded} products", flush=True)
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    shop_pb2_grpc.add_CatalogServiceServicer_to_server(CatalogServicer(), server)
    shop_pb2_grpc.add_CartServiceServicer_to_server(CartServicer(), server)
    shop_pb2_grpc.add_OrderServiceServicer_to_server(OrderServicer(payment_target=payment_target), server)
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"[ShopService gRPC] listening on :{port}", flush=True)
    return server


if __name__ == "__main__":
    srv = serve()
    srv.wait_for_termination()
