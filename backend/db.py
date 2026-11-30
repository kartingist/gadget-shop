"""SQLite persistence layer for catalog, carts, orders, and payment intents."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "shop.db"


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path or DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id TEXT PRIMARY KEY,
                sku TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                category_label TEXT NOT NULL,
                price_rub INTEGER NOT NULL,
                stock INTEGER NOT NULL,
                short_description TEXT NOT NULL,
                description TEXT NOT NULL,
                image_url TEXT NOT NULL,
                specs_json TEXT NOT NULL,
                badge TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS cart_items (
                session_id TEXT NOT NULL,
                product_id TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                PRIMARY KEY (session_id, product_id),
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                customer_name TEXT NOT NULL,
                customer_email TEXT NOT NULL,
                shipping_address TEXT NOT NULL,
                delivery_method TEXT NOT NULL,
                items_json TEXT NOT NULL,
                subtotal_rub INTEGER NOT NULL,
                shipping_rub INTEGER NOT NULL,
                total_rub INTEGER NOT NULL,
                status TEXT NOT NULL,
                payment_intent_id TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS payment_intents (
                id TEXT PRIMARY KEY,
                order_id TEXT NOT NULL,
                amount_rub INTEGER NOT NULL,
                currency TEXT NOT NULL,
                status TEXT NOT NULL,
                card_last4 TEXT NOT NULL DEFAULT '',
                failure_reason TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def seed_products(products: list[dict], db_path: Path | None = None) -> int:
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count > 0:
            return count
        for p in products:
            conn.execute(
                """
                INSERT INTO products (
                    id, sku, name, category, category_label, price_rub, stock,
                    short_description, description, image_url, specs_json, badge
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    p["id"],
                    p["sku"],
                    p["name"],
                    p["category"],
                    p["category_label"],
                    p["price_rub"],
                    p["stock"],
                    p["short_description"],
                    p["description"],
                    p["image_url"],
                    json.dumps(p["specs"], ensure_ascii=False),
                    p.get("badge", ""),
                ),
            )
        conn.commit()
        return len(products)
    finally:
        conn.close()
