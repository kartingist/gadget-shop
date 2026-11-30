import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import type { Cart, Category, HealthInfo, Order, PaymentResult, Product } from "./types";

const fmtRub = (v: number) => new Intl.NumberFormat("ru-RU").format(v) + " ₽";

const CARD_PRESETS = [
  { label: "Успех (мгновенно)", num: "4242 4242 4242 4242", hint: "SUCCEEDED" },
  { label: "3-D Secure (код 1234)", num: "4000 0000 0000 0001", hint: "3DS CHALLENGE" },
  { label: "Отказ: нет средств", num: "4000 0000 0000 0002", hint: "ISO 51" },
  { label: "Отказ: блок банка", num: "4000 0000 0000 0003", hint: "ISO 05" },
];

export default function App() {
  const catalogRef = useRef<HTMLElement | null>(null);

  const [health, setHealth] = useState<HealthInfo | null>(null);
  const [categories, setCategories] = useState<Category[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [grpcMs, setGrpcMs] = useState<number | null>(null);

  const [activeCategory, setActiveCategory] = useState("all");
  const [search, setSearch] = useState("");
  const [sortBy, setSortBy] = useState("default");

  const [cart, setCart] = useState<Cart>({ session_id: "", items: [], total_items: 0, subtotal_rub: 0 });
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null);
  const [cartOpen, setCartOpen] = useState(false);
  const [ordersOpen, setOrdersOpen] = useState(false);
  const [orders, setOrders] = useState<Order[]>([]);

  // Checkout + Acquiring state
  const [checkoutOpen, setCheckoutOpen] = useState(false);
  const [checkoutStep, setCheckoutStep] = useState<"shipping" | "payment" | "3ds" | "receipt">("shipping");
  const [customerName, setCustomerName] = useState("Евгений Сафончик");
  const [customerEmail, setCustomerEmail] = useState("evgeny@kronos.studio");
  const [deliveryMethod, setDeliveryMethod] = useState<"courier" | "pickup">("courier");
  const [shippingAddress, setShippingAddress] = useState("Москва, ул. Тверская, 12, кв. 44");

  const [activeOrder, setActiveOrder] = useState<Order | null>(null);
  const [cardNumber, setCardNumber] = useState("4242 4242 4242 4242");
  const [expiry, setExpiry] = useState("12/28");
  const [cvc, setCvc] = useState("777");
  const [cardholder, setCardholder] = useState("EVGENY SAFONCHIK");
  const [threeDsCode, setThreeDsCode] = useState("");
  const [paymentResult, setPaymentResult] = useState<PaymentResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [toast, setToast] = useState("");

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast((cur) => (cur === msg ? "" : cur)), 2600);
  };

  const refreshCart = async () => {
    const c = await api.cart();
    setCart(c);
  };

  const refreshOrders = async () => {
    const res = await api.orders();
    setOrders(res.orders || []);
  };

  useEffect(() => {
    api.health().then(setHealth).catch(() => {});
    api.categories().then((r) => setCategories(r.categories || [])).catch(() => {});
    refreshCart().catch(() => {});
    refreshOrders().catch(() => {});
  }, []);

  useEffect(() => {
    const t = setTimeout(() => {
      api
        .products({ category: activeCategory, search, sort_by: sortBy })
        .then((r) => {
          setProducts(r.products || []);
          if (typeof r.grpc_ms === "number") setGrpcMs(r.grpc_ms);
        })
        .catch((e) => showToast(e.message));
    }, 120);
    return () => clearTimeout(t);
  }, [activeCategory, search, sortBy]);

  const handleAdd = async (productId: string) => {
    try {
      const c = await api.addToCart(productId, 1);
      setCart(c);
      showToast("Добавлено в корзину");
    } catch (e: unknown) {
      showToast(e instanceof Error ? e.message : "Ошибка");
    }
  };

  const handleUpdateQty = async (productId: string, qty: number) => {
    try {
      const c = await api.updateCartItem(productId, qty);
      setCart(c);
    } catch (e: unknown) {
      showToast(e instanceof Error ? e.message : "Ошибка");
    }
  };

  const handleRemove = async (productId: string) => {
    const c = await api.removeCartItem(productId);
    setCart(c);
  };

  const openCheckout = () => {
    setCartOpen(false);
    setErrorMsg("");
    setPaymentResult(null);
    setThreeDsCode("");
    setCheckoutStep("shipping");
    setCheckoutOpen(true);
  };

  const handleCreateOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErrorMsg("");
    try {
      const order = await api.createOrder({
        customer_name: customerName,
        customer_email: customerEmail,
        shipping_address: shippingAddress,
        delivery_method: deliveryMethod,
      });
      setActiveOrder(order);
      await refreshCart();
      await refreshOrders();
      const p = await api.products({ category: activeCategory, search, sort_by: sortBy });
      setProducts(p.products || []);
      setCheckoutStep("payment");
    } catch (err: unknown) {
      setErrorMsg(err instanceof Error ? err.message : "Ошибка создания заказа");
    } finally {
      setBusy(false);
    }
  };

  const submitPayment = async (codeOverride?: string) => {
    if (!activeOrder) return;
    setBusy(true);
    setErrorMsg("");
    try {
      const res = await api.confirmPayment(activeOrder.payment_intent_id, {
        card_number: cardNumber,
        expiry,
        cvc,
        cardholder,
        three_ds_code: codeOverride ?? threeDsCode,
      });
      setPaymentResult(res);
      if (res.requires_3ds) {
        setCheckoutStep("3ds");
      } else {
        setCheckoutStep("receipt");
        await refreshOrders();
      }
    } catch (err: unknown) {
      setErrorMsg(err instanceof Error ? err.message : "Ошибка оплаты");
    } finally {
      setBusy(false);
    }
  };

  const payExistingOrder = (ord: Order) => {
    setOrdersOpen(false);
    setActiveOrder(ord);
    setErrorMsg("");
    setPaymentResult(null);
    setThreeDsCode("");
    setCheckoutStep("payment");
    setCheckoutOpen(true);
  };

  const totalCatalogCount = categories.reduce((acc, c) => acc + c.count, 0);
  const freeShipProgress = Math.min(100, Math.round((cart.subtotal_rub / 15000) * 100));

  return (
    <div>
      {/* Topbar */}
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand-cell">
            <span className="brand-mark" />
            <span className="brand-name">ATELIER KRONOS</span>
            <span className={`grpc-pill ${health?.status === "ok" ? "ok" : ""}`}>
              {health?.status === "ok"
                ? `gRPC :50051/:50052 · ${grpcMs ?? health.grpc.latency_ms} ms`
                : "gRPC OFFLINE"}
            </span>
          </div>

          <div className="search-cell">
            <input
              className="search-input"
              placeholder="Поиск устройств, артикула или характеристик..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <div className="actions-cell">
            <button
              className="nav-btn"
              onClick={() => {
                refreshOrders();
                setOrdersOpen(true);
              }}
            >
              ЗАКАЗЫ ({orders.length})
            </button>
            <button
              className={`nav-btn primary ${cart.total_items > 0 ? "has-items" : ""}`}
              onClick={() => setCartOpen(true)}
            >
              КОРЗИНА ({cart.total_items}) · {fmtRub(cart.subtotal_rub)}
            </button>
          </div>
        </div>
      </header>

      {/* Editorial Hero */}
      <section className="hero">
        <div className="hero-frame">
          <img className="hero-img" src="/images/hero.jpg" alt="Atelier Kronos Studio Setup" />
          <div className="hero-scrim" />
          <div className="hero-content">
            <div className="hero-eyebrow">SERIES 01 // PRECISION HARDWARE & AUDIO</div>
            <h1 className="hero-title">Инструменты для рабочего места без компромиссов</h1>
            <p className="hero-sub">
              Фрезерованные механические клавиатуры, референсное аудио, точная оптика и питание GaN.
              25 отобранных позиций, работающих поверх gRPC-бэкенда.
            </p>
            <button
              className="hero-cta"
              onClick={() => catalogRef.current?.scrollIntoView({ behavior: "smooth" })}
            >
              ОТКРЫТЬ КАТАЛОГ
            </button>
          </div>
        </div>
      </section>

      {/* Filter & Sort Subbar */}
      <section className="subbar" ref={catalogRef}>
        <div className="cat-strip">
          <button
            className={`cat-tab ${activeCategory === "all" ? "active" : ""}`}
            onClick={() => setActiveCategory("all")}
          >
            Все ({totalCatalogCount || 25})
          </button>
          {categories.map((cat) => (
            <button
              key={cat.id}
              className={`cat-tab ${activeCategory === cat.id ? "active" : ""}`}
              onClick={() => setActiveCategory(cat.id)}
            >
              {cat.label} ({cat.count})
            </button>
          ))}
        </div>

        <div className="sort-box">
          <span className="sort-label">Сортировка</span>
          <select className="sort-select" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
            <option value="default">По артикулу</option>
            <option value="price_asc">Сначала дешевле</option>
            <option value="price_desc">Сначала дороже</option>
            <option value="name">По названию</option>
          </select>
        </div>
      </section>

      {/* Catalog */}
      <main className="catalog-wrap">
        <div className="catalog-meta">
          <span>ПОКАЗАНО ПОЗИЦИЙ: {products.length}</span>
          <span>БЕСПЛАТАНЯ ДОСТАВКА ОТ 15 000 ₽</span>
        </div>

        <div className="product-grid">
          {products.map((p) => (
            <article key={p.id} className="card">
              <div className="card-media" onClick={() => setSelectedProduct(p)}>
                <img src={p.image_url} alt={p.name} loading="lazy" />
                {p.badge && <span className="card-badge">{p.badge}</span>}
              </div>

              <div className="card-body">
                <div className="card-meta-row">
                  <span>{p.category_label}</span>
                  <span>{p.stock > 0 ? `${p.stock} в наличии` : "Нет в наличии"}</span>
                </div>
                <h2 className="card-title" onClick={() => setSelectedProduct(p)}>
                  {p.name}
                </h2>
                <p className="card-desc">{p.short_description}</p>
              </div>

              <div className="card-foot">
                <div className="card-price">{fmtRub(p.price_rub)}</div>
                <button
                  className="add-btn"
                  disabled={p.stock <= 0}
                  onClick={() => handleAdd(p.id)}
                >
                  {p.stock > 0 ? "+ В КОРЗИНУ" : "РАСПРОДАНО"}
                </button>
              </div>
            </article>
          ))}
        </div>
      </main>

      {/* Product Spec Modal */}
      {selectedProduct && (
        <div className="backdrop center" onClick={() => setSelectedProduct(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="panel-head">
              <h3 className="panel-title">
                {selectedProduct.sku} · {selectedProduct.category_label}
              </h3>
              <button className="close-btn" onClick={() => setSelectedProduct(null)}>
                ЗАКРЫТЬ
              </button>
            </div>
            <div className="panel-body spec-modal-grid">
              <div className="spec-modal-media">
                <img
                  src={selectedProduct.image_url}
                  alt={selectedProduct.name}
                />
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                <h2 style={{ margin: 0, fontSize: 22 }}>{selectedProduct.name}</h2>
                <div className="mono" style={{ fontSize: 20, fontWeight: 600, color: "var(--accent)" }}>
                  {fmtRub(selectedProduct.price_rub)}
                </div>
                <p style={{ margin: 0, fontSize: 14, lineHeight: 1.6, color: "var(--ink-secondary)" }}>
                  {selectedProduct.description}
                </p>
                <div style={{ marginTop: 6 }}>
                  {selectedProduct.specs.map((s) => (
                    <div key={s.key} className="spec-row">
                      <span className="spec-k">{s.key}</span>
                      <span className="spec-v">{s.value}</span>
                    </div>
                  ))}
                  <div className="spec-row">
                    <span className="spec-k">Остаток на складе</span>
                    <span className="spec-v">{selectedProduct.stock} шт.</span>
                  </div>
                </div>
                <div style={{ marginTop: "auto", paddingTop: 12 }}>
                  <button
                    className="btn-primary"
                    disabled={selectedProduct.stock <= 0}
                    onClick={() => {
                      handleAdd(selectedProduct.id);
                      setSelectedProduct(null);
                    }}
                  >
                    ДОБАВИТЬ В КОРЗИНУ — {fmtRub(selectedProduct.price_rub)}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Cart Drawer */}
      {cartOpen && (
        <div className="backdrop" onClick={() => setCartOpen(false)}>
          <div className="drawer" onClick={(e) => e.stopPropagation()}>
            <div className="panel-head">
              <h3 className="panel-title">КОРЗИНА ({cart.total_items})</h3>
              <button className="close-btn" onClick={() => setCartOpen(false)}>
                ЗАКРЫТЬ
              </button>
            </div>
            <div className="panel-body">
              <div style={{ marginBottom: 16, paddingBottom: 14, borderBottom: "1px solid var(--border-subtle)" }}>
                <div className="mono" style={{ fontSize: 11, color: "var(--ink-secondary)", marginBottom: 8 }}>
                  {cart.subtotal_rub >= 15000
                    ? "БЕСПЛАТНАЯ ДОСТАВКА АКТИВИРОВАНА"
                    : `ДО БЕСПЛАТНОЙ ДОСТАВКИ: ${fmtRub(15000 - cart.subtotal_rub)}`}
                </div>
                <div style={{ height: 4, background: "var(--border-subtle)", borderRadius: 2, overflow: "hidden" }}>
                  <div style={{ height: "100%", width: `${freeShipProgress}%`, background: "var(--accent)" }} />
                </div>
              </div>

              {cart.items.length === 0 ? (
                <p className="mono" style={{ fontSize: 12, color: "var(--ink-muted)" }}>
                  Корзина пуста. Выберите устройства в каталоге.
                </p>
              ) : (
                cart.items.map((item) => (
                  <div key={item.product.id} className="cart-row">
                    <img src={item.product.image_url} alt={item.product.name} className="cart-thumb" />
                    <div>
                      <div style={{ fontWeight: 600, fontSize: 14 }}>{item.product.name}</div>
                      <div className="mono" style={{ fontSize: 11, color: "var(--ink-muted)", marginTop: 2 }}>
                        {item.product.sku} · {fmtRub(item.product.price_rub)}
                      </div>
                      <div style={{ marginTop: 8, display: "flex", gap: 12, alignItems: "center" }}>
                        <div className="qty-ctrl">
                          <button onClick={() => handleUpdateQty(item.product.id, Math.max(1, item.quantity - 1))}>-</button>
                          <span>{item.quantity}</span>
                          <button onClick={() => handleUpdateQty(item.product.id, item.quantity + 1)}>+</button>
                        </div>
                        <button
                          className="mono"
                          style={{ border: "none", background: "none", fontSize: 11, cursor: "pointer", color: "var(--status-err)" }}
                          onClick={() => handleRemove(item.product.id)}
                        >
                          УДАЛИТЬ
                        </button>
                      </div>
                    </div>
                    <div className="mono" style={{ fontWeight: 600, fontSize: 13 }}>
                      {fmtRub(item.line_total_rub)}
                    </div>
                  </div>
                ))
              )}
            </div>
            <div className="panel-foot">
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 14 }} className="mono">
                <span style={{ color: "var(--ink-secondary)" }}>ИТОГО</span>
                <strong>{fmtRub(cart.subtotal_rub)}</strong>
              </div>
              <button className="btn-primary" disabled={cart.items.length === 0} onClick={openCheckout}>
                ПЕРЕЙТИ К ОФОРМЛЕНИЮ
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Checkout & Acquiring Terminal Modal */}
      {checkoutOpen && (
        <div className="backdrop center" onClick={() => setCheckoutOpen(false)}>
          <div className="modal" style={{ maxWidth: 560 }} onClick={(e) => e.stopPropagation()}>
            <div className="panel-head">
              <h3 className="panel-title">
                {checkoutStep === "shipping" && "ОФОРМЛЕНИЕ ЗАКАЗА // ШАГ 1/2"}
                {checkoutStep === "payment" && "KRONOS.PAY // ТЕСТОВЫЙ ЭКВАЙРИНГ"}
                {checkoutStep === "3ds" && "3-D SECURE // ПОДТВЕРЖДЕНИЕ"}
                {checkoutStep === "receipt" && "ЧЕК ОПЕРАЦИИ // GRPC GATEWAY"}
              </h3>
              <button className="close-btn" onClick={() => setCheckoutOpen(false)}>
                ЗАКРЫТЬ
              </button>
            </div>

            <div className="panel-body">
              {errorMsg && <div className="alert err">{errorMsg}</div>}

              {checkoutStep === "shipping" && (
                <form onSubmit={handleCreateOrder}>
                  <div className="field">
                    <label>Имя и фамилия</label>
                    <input value={customerName} onChange={(e) => setCustomerName(e.target.value)} required />
                  </div>
                  <div className="field">
                    <label>Email для чека</label>
                    <input type="email" value={customerEmail} onChange={(e) => setCustomerEmail(e.target.value)} required />
                  </div>
                  <div className="field">
                    <label>Способ получения</label>
                    <select
                      value={deliveryMethod}
                      onChange={(e) => setDeliveryMethod(e.target.value as "courier" | "pickup")}
                    >
                      <option value="courier">
                        Курьерская доставка ({cart.subtotal_rub >= 15000 ? "0 ₽" : "490 ₽"})
                      </option>
                      <option value="pickup">Самовывоз из студии KRONOS (0 ₽)</option>
                    </select>
                  </div>
                  {deliveryMethod === "courier" && (
                    <div className="field">
                      <label>Адрес доставки</label>
                      <input value={shippingAddress} onChange={(e) => setShippingAddress(e.target.value)} required />
                    </div>
                  )}
                  <button className="btn-primary" type="submit" disabled={busy}>
                    {busy ? "СОЗДАНИЕ ЗАКАЗА ПО GRPC..." : "ПОДТВЕРДИТЬ И ПЕРЕЙТИ К ОПАЛТЕ"}
                  </button>
                </form>
              )}

              {checkoutStep === "payment" && activeOrder && (
                <div>
                  <div className="alert">
                    ЗАКАЗ <strong>{activeOrder.id}</strong> · К ОПЛАТЕ:{" "}
                    <strong style={{ color: "var(--accent)" }}>{fmtRub(activeOrder.total_rub)}</strong>
                    <br />
                    <span style={{ color: "var(--ink-muted)" }}>INTENT: {activeOrder.payment_intent_id}</span>
                  </div>

                  <div className="mono" style={{ fontSize: 11, color: "var(--ink-muted)", marginBottom: 8 }}>
                    БЫСТРЫЙ ВЫБОР ТЕСТОВОЙ КАРТЫ:
                  </div>
                  <div className="preset-grid">
                    {CARD_PRESETS.map((pr) => (
                      <button
                        key={pr.num}
                        type="button"
                        className="preset-btn"
                        onClick={() => setCardNumber(pr.num)}
                      >
                        <div style={{ fontWeight: 600 }}>{pr.label}</div>
                        <div style={{ color: "var(--ink-muted)", marginTop: 2 }}>
                          {pr.num} · {pr.hint}
                        </div>
                      </button>
                    ))}
                  </div>

                  <div className="field">
                    <label>Номер карты</label>
                    <input
                      className="mono"
                      value={cardNumber}
                      onChange={(e) => setCardNumber(e.target.value)}
                      placeholder="4242 4242 4242 4242"
                    />
                  </div>
                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                    <div className="field">
                      <label>Срок (MM/YY)</label>
                      <input className="mono" value={expiry} onChange={(e) => setExpiry(e.target.value)} />
                    </div>
                    <div className="field">
                      <label>CVC / CVV</label>
                      <input className="mono" value={cvc} onChange={(e) => setCvc(e.target.value)} />
                    </div>
                  </div>
                  <div className="field">
                    <label>Держатель карты</label>
                    <input className="mono" value={cardholder} onChange={(e) => setCardholder(e.target.value)} />
                  </div>
                  <button className="btn-primary" disabled={busy} onClick={() => submitPayment("")}>
                    {busy ? "ПРОЦЕССИНГ ЧЕРЕЗ GRPC..." : `ОПЛАТИТЬ ${fmtRub(activeOrder.total_rub)}`}
                  </button>
                </div>
              )}

              {checkoutStep === "3ds" && (
                <div>
                  <div className="alert">
                    Банк-эмитент запросил подтверждение <strong>3-D Secure</strong>.
                    <br />
                    Для успешной оплаты введите тестовый код: <strong style={{ color: "var(--accent)" }}>1234</strong>
                  </div>
                  <div className="field">
                    <label>Одноразовый SMS-код</label>
                    <input
                      className="mono"
                      value={threeDsCode}
                      onChange={(e) => setThreeDsCode(e.target.value)}
                      placeholder="1234"
                    />
                  </div>
                  <button className="btn-primary" disabled={busy} onClick={() => submitPayment(threeDsCode)}>
                    {busy ? "ПРОВЕРКА 3DS..." : "ПОДТВЕРДИТЬ ПЛАТЁЖ"}
                  </button>
                </div>
              )}

              {checkoutStep === "receipt" && paymentResult && (
                <div>
                  {paymentResult.intent.status === "SUCCEEDED" ? (
                    <div className="alert ok">ОПЛАТА ПРОШЛА УСПЕШНО · СТАТУС ЗАКАЗА: PAID</div>
                  ) : (
                    <div className="alert err">ОПЛАТА ОТКЛОНЕНА: {paymentResult.intent.failure_reason}</div>
                  )}

                  <div style={{ marginBottom: 18 }}>
                    <div className="spec-row">
                      <span className="spec-k">Заказ</span>
                      <span className="spec-v">{paymentResult.intent.order_id}</span>
                    </div>
                    <div className="spec-row">
                      <span className="spec-k">Сумма</span>
                      <span className="spec-v">{fmtRub(paymentResult.intent.amount_rub)}</span>
                    </div>
                    <div className="spec-row">
                      <span className="spec-k">Карта</span>
                      <span className="spec-v">•••• {paymentResult.intent.card_last4}</span>
                    </div>
                    {paymentResult.receipt_number && (
                      <div className="spec-row">
                        <span className="spec-k">Номер чека</span>
                        <span className="spec-v">{paymentResult.receipt_number}</span>
                      </div>
                    )}
                    <div className="spec-row">
                      <span className="spec-k">gRPC Trace ID</span>
                      <span className="spec-v">{paymentResult.gateway_trace_id}</span>
                    </div>
                  </div>

                  {paymentResult.intent.status !== "SUCCEEDED" ? (
                    <button className="btn-primary" onClick={() => setCheckoutStep("payment")}>
                      ПОПРОБОВАТЬ ДРУГУЮ КАРТУ
                    </button>
                  ) : (
                    <button className="btn-primary" onClick={() => setCheckoutOpen(false)}>
                      ВЕРНУТЬСЯ В КАТАЛОГ
                    </button>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Orders Modal */}
      {ordersOpen && (
        <div className="backdrop center" onClick={() => setOrdersOpen(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="panel-head">
              <h3 className="panel-title">ИСТОРИЯ ЗАКАЗОВ ({orders.length})</h3>
              <button className="close-btn" onClick={() => setOrdersOpen(false)}>
                ЗАКРЫТЬ
              </button>
            </div>
            <div className="panel-body">
              {orders.length === 0 ? (
                <p className="mono" style={{ fontSize: 12, color: "var(--ink-muted)" }}>
                  Заказов пока нет.
                </p>
              ) : (
                orders.map((o) => (
                  <div
                    key={o.id}
                    style={{
                      border: "1px solid var(--border-subtle)",
                      borderRadius: 4,
                      padding: 16,
                      marginBottom: 12,
                      background: "var(--bg-canvas)",
                    }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }} className="mono">
                      <strong>{o.id}</strong>
                      <span
                        style={{
                          color:
                            o.status === "PAID"
                              ? "var(--status-ok)"
                              : o.status === "PAYMENT_FAILED"
                              ? "var(--status-err)"
                              : "var(--accent)",
                          fontWeight: 600,
                        }}
                      >
                        {o.status}
                      </span>
                    </div>
                    <div className="mono" style={{ fontSize: 12, color: "var(--ink-secondary)", marginBottom: 8 }}>
                      {o.customer_name} · {o.shipping_address} · {fmtRub(o.total_rub)}
                    </div>
                    <div className="mono" style={{ fontSize: 11, color: "var(--ink-muted)" }}>
                      {o.items.map((it) => `${it.name} ×${it.quantity}`).join(" / ")}
                    </div>
                    {o.status !== "PAID" && (
                      <div style={{ marginTop: 12 }}>
                        <button className="btn-secondary" onClick={() => payExistingOrder(o)}>
                          ОПЛАТИТЬ ЗАКАЗ
                        </button>
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {toast && <div className="toast">{toast}</div>}
    </div>
  );
}
