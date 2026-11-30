export interface ProductSpec {
  key: string;
  value: string;
}

export interface Product {
  id: string;
  sku: string;
  name: string;
  category: string;
  category_label: string;
  price_rub: number;
  stock: number;
  short_description: string;
  description: string;
  image_url: string;
  specs: ProductSpec[];
  badge: string;
}

export interface Category {
  id: string;
  label: string;
  count: number;
}

export interface CartItem {
  product: Product;
  quantity: number;
  line_total_rub: number;
}

export interface Cart {
  session_id: string;
  items: CartItem[];
  total_items: number;
  subtotal_rub: number;
}

export interface OrderItem {
  product_id: string;
  sku: string;
  name: string;
  price_rub: number;
  quantity: number;
  line_total_rub: number;
}

export interface Order {
  id: string;
  session_id: string;
  customer_name: string;
  customer_email: string;
  shipping_address: string;
  delivery_method: string;
  items: OrderItem[];
  subtotal_rub: number;
  shipping_rub: number;
  total_rub: number;
  status: string;
  payment_intent_id: string;
  created_at: string;
}

export interface PaymentIntent {
  id: string;
  order_id: string;
  amount_rub: number;
  currency: string;
  status: string;
  card_last4: string;
  failure_reason: string;
  created_at: string;
  updated_at: string;
}

export interface PaymentResult {
  intent: PaymentIntent;
  requires_3ds: boolean;
  receipt_number: string;
  gateway_trace_id: string;
}

export interface HealthInfo {
  status: string;
  grpc: {
    shop_service: string;
    payment_service: string;
    categories_count: number;
    latency_ms: number;
  };
}
