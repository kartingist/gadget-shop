import type { Cart, Category, HealthInfo, Order, PaymentResult, Product } from "./types";

const SESSION_KEY = "modul_shop_session_id";

export function getSessionId(): string {
  let id = localStorage.getItem(SESSION_KEY);
  if (!id) {
    id = "sess_" + Math.random().toString(36).slice(2, 12);
    localStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "X-Session-Id": getSessionId(),
      ...(init?.headers ?? {}),
    },
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `HTTP ${res.status}`);
  }
  return data as T;
}

export const api = {
  health: () => request<HealthInfo>("/api/health"),
  categories: () => request<{ categories: Category[] }>("/api/categories"),
  products: (params: { category?: string; search?: string; sort_by?: string }) => {
    const qs = new URLSearchParams();
    if (params.category && params.category !== "all") qs.set("category", params.category);
    if (params.search) qs.set("search", params.search);
    if (params.sort_by) qs.set("sort_by", params.sort_by);
    return request<{ products: Product[]; total: number; grpc_ms?: number }>(`/api/products?${qs.toString()}`);
  },
  cart: () => request<Cart>("/api/cart"),
  addToCart: (product_id: string, quantity = 1) =>
    request<Cart>("/api/cart/items", {
      method: "POST",
      body: JSON.stringify({ product_id, quantity }),
    }),
  updateCartItem: (product_id: string, quantity: number) =>
    request<Cart>(`/api/cart/items/${product_id}`, {
      method: "PATCH",
      body: JSON.stringify({ quantity }),
    }),
  removeCartItem: (product_id: string) =>
    request<Cart>(`/api/cart/items/${product_id}`, {
      method: "DELETE",
    }),
  createOrder: (body: {
    customer_name: string;
    customer_email: string;
    shipping_address: string;
    delivery_method: string;
  }) =>
    request<Order>("/api/orders", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  orders: () => request<{ orders: Order[] }>("/api/orders"),
  confirmPayment: (
    paymentIntentId: string,
    body: {
      card_number: string;
      expiry: string;
      cvc: string;
      cardholder: string;
      three_ds_code?: string;
    }
  ) =>
    request<PaymentResult>(`/api/payments/${paymentIntentId}/confirm`, {
      method: "POST",
      body: JSON.stringify(body),
    }),
};
