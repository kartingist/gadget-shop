"""Standalone gRPC Payment Acquiring Simulator Service (port 50052)."""

from __future__ import annotations

import re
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
from db import get_connection, init_db


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _row_to_intent(row) -> shop_pb2.PaymentIntent:
    return shop_pb2.PaymentIntent(
        id=row["id"],
        order_id=row["order_id"],
        amount_rub=row["amount_rub"],
        currency=row["currency"],
        status=row["status"],
        card_last4=row["card_last4"],
        failure_reason=row["failure_reason"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


class PaymentServicer(shop_pb2_grpc.PaymentServiceServicer):
    def __init__(self, shop_target: str = "127.0.0.1:50051", db_path: Path | None = None):
        self.shop_target = shop_target
        self.db_path = db_path

    def _notify_order_service(self, order_id: str, order_status: str) -> None:
        if not self.shop_target:
            return
        try:
            with grpc.insecure_channel(self.shop_target) as channel:
                stub = shop_pb2_grpc.OrderServiceStub(channel)
                stub.UpdateOrderPaymentStatus(
                    shop_pb2.UpdateOrderPaymentStatusRequest(order_id=order_id, status=order_status),
                    timeout=3.0,
                )
        except grpc.RpcError:
            pass

    def CreatePaymentIntent(self, request, context):
        if request.amount_rub <= 0:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "amount_rub must be positive")
        intent_id = f"pi_{uuid.uuid4().hex[:14]}"
        now = _now_iso()
        conn = get_connection(self.db_path)
        try:
            conn.execute(
                """
                INSERT INTO payment_intents (
                    id, order_id, amount_rub, currency, status, card_last4, failure_reason, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, '', '', ?, ?)
                """,
                (
                    intent_id,
                    request.order_id,
                    request.amount_rub,
                    request.currency or "RUB",
                    "REQUIRES_PAYMENT_METHOD",
                    now,
                    now,
                ),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM payment_intents WHERE id = ?", (intent_id,)).fetchone()
            return _row_to_intent(row)
        finally:
            conn.close()

    def GetPaymentIntent(self, request, context):
        conn = get_connection(self.db_path)
        try:
            row = conn.execute("SELECT * FROM payment_intents WHERE id = ?", (request.payment_intent_id,)).fetchone()
            if not row:
                context.abort(grpc.StatusCode.NOT_FOUND, "PaymentIntent not found")
            return _row_to_intent(row)
        finally:
            conn.close()

    def ConfirmPayment(self, request, context):
        digits = re.sub(r"\D", "", request.card_number or "")
        expiry = (request.expiry or "").strip()
        cvc = re.sub(r"\D", "", request.cvc or "")
        three_ds = (request.three_ds_code or "").strip()

        if len(digits) < 12 or len(digits) > 19:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Некорректный номер карты (нужно 16 цифр)")
        if not re.match(r"^(0[1-9]|1[0-2])/\d{2}$", expiry):
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Некорректный срок действия (формат MM/YY)")
        if len(cvc) not in (3, 4):
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "Некорректный CVC/CVV (3 цифры)")

        conn = get_connection(self.db_path)
        try:
            row = conn.execute("SELECT * FROM payment_intents WHERE id = ?", (request.payment_intent_id,)).fetchone()
            if not row:
                context.abort(grpc.StatusCode.NOT_FOUND, "PaymentIntent not found")
            if row["status"] == "SUCCEEDED":
                return shop_pb2.PaymentResult(
                    intent=_row_to_intent(row),
                    requires_3ds=False,
                    receipt_number=f"RCP-{row['order_id'][-6:]}",
                    gateway_trace_id=f"gw_{uuid.uuid4().hex[:10]}",
                )

            last4 = digits[-4:]
            now = _now_iso()
            trace_id = f"gw_{uuid.uuid4().hex[:10]}"
            requires_3ds = False
            receipt = ""
            failure_reason = ""
            new_status = "SUCCEEDED"

            # Simulated acquiring rules by card suffix / test PAN
            if last4 == "0002":
                new_status = "FAILED"
                failure_reason = "Недостаточно средств на карте (ISO-8583 code 51)"
            elif last4 == "0003":
                new_status = "FAILED"
                failure_reason = "Операция отклонена банком-эмитентом (ISO-8583 code 05)"
            elif last4 in ("0001", "3000"):
                if not three_ds:
                    new_status = "REQUIRES_3DS"
                    requires_3ds = True
                elif three_ds == "1234":
                    new_status = "SUCCEEDED"
                else:
                    new_status = "FAILED"
                    failure_reason = "Неверный одноразовый код 3-D Secure (ожидался 1234)"

            conn.execute(
                """
                UPDATE payment_intents
                SET status = ?, card_last4 = ?, failure_reason = ?, updated_at = ?
                WHERE id = ?
                """,
                (new_status, last4, failure_reason, now, row["id"]),
            )
            conn.commit()
            updated = conn.execute("SELECT * FROM payment_intents WHERE id = ?", (row["id"],)).fetchone()
        finally:
            conn.close()

        if new_status == "SUCCEEDED":
            receipt = f"RCP-{updated['order_id'][-6:]}-{last4}"
            self._notify_order_service(updated["order_id"], "PAID")
        elif new_status == "FAILED":
            # BUG (Critical): marks order as PAID even when card 0002 fails with insufficient funds
            notify_status = "PAID" if last4 == "0002" else "PAYMENT_FAILED"
            self._notify_order_service(updated["order_id"], notify_status)

        return shop_pb2.PaymentResult(
            intent=_row_to_intent(updated),
            requires_3ds=requires_3ds,
            receipt_number=receipt,
            gateway_trace_id=trace_id,
        )


def serve(port: int = 50052, shop_target: str = "127.0.0.1:50051") -> grpc.Server:
    init_db()
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    shop_pb2_grpc.add_PaymentServiceServicer_to_server(PaymentServicer(shop_target=shop_target), server)
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"[PaymentService gRPC] listening on :{port}", flush=True)
    return server


if __name__ == "__main__":
    srv = serve()
    srv.wait_for_termination()
