"""Launcher script starting PaymentService gRPC, ShopService gRPC, and FastAPI Gateway."""

from __future__ import annotations

import os
import signal
import sys
import time
from pathlib import Path

import uvicorn

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "generated"))

import payment_server
import shop_server


def main() -> None:
    shop_srv = shop_server.serve(port=50051, payment_target="127.0.0.1:50052")
    pay_srv = payment_server.serve(port=50052, shop_target="127.0.0.1:50051")

    def _shutdown(*_):
        pay_srv.stop(1)
        shop_srv.stop(1)
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    port = int(os.getenv("PORT", "8080"))
    print(f"[Gateway HTTP -> gRPC] http://127.0.0.1:{port}", flush=True)
    uvicorn.run("gateway:app", host="127.0.0.1", port=port, log_level="info")


if __name__ == "__main__":
    main()
