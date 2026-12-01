# REST API Specification
## E-Commerce Backend API (`/api/v1/`)

**Version:** 1.0  
**Status:** Draft — Pending Review  
**Auth Scheme:** `Authorization: Bearer <jwt_access_token>`  

---

## 1. Authentication & Accounts (`/api/v1/auth/`)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/v1/auth/register/` | Public | Register a new default `User` |
| `POST` | `/api/v1/auth/login/` | Public | Obtain JWT `access` & `refresh` tokens |
| `POST` | `/api/v1/auth/token/refresh/` | Public | Refresh `access` token using `refresh` token |
| `POST` | `/api/v1/auth/logout/` | Authenticated | Blacklist `refresh` token |
| `GET/PATCH` | `/api/v1/auth/me/` | Authenticated | View or update logged-in user's profile |
| `GET/POST` | `/api/v1/auth/addresses/` | Authenticated | List or add shipping addresses |
| `GET/PATCH/DELETE` | `/api/v1/auth/addresses/{id}/` | Authenticated | Retrieve, update, or delete an address |

---

## 2. Catalog (`/api/v1/catalog/`)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/v1/catalog/categories/` | Public | List active categories |
| `POST` | `/api/v1/catalog/categories/` | Admin | Create a category |
| `GET/PATCH/DELETE` | `/api/v1/catalog/categories/{slug}/` | Public (`GET`) / Admin | Retrieve, update, or delete category |
| `GET` | `/api/v1/catalog/products/` | Public | List products (supports `?search=`, `?category=`, `?min_price=`, `?max_price=`, `?ordering=`) |
| `POST` | `/api/v1/catalog/products/` | Admin | Create a product |
| `GET/PATCH/DELETE` | `/api/v1/catalog/products/{slug}/` | Public (`GET`) / Admin | Retrieve, update, or delete product |

---

## 3. Shopping Cart (`/api/v1/cart/`)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/v1/cart/` | Authenticated | Get current user's cart with items & total |
| `POST` | `/api/v1/cart/items/` | Authenticated | Add product to cart (`{product_id, quantity}`) |
| `PATCH` | `/api/v1/cart/items/{id}/` | Authenticated | Update cart item quantity (`{quantity}`) |
| `DELETE` | `/api/v1/cart/items/{id}/` | Authenticated | Remove item from cart |
| `DELETE` | `/api/v1/cart/clear/` | Authenticated | Remove all items from cart |

---

## 4. Orders (`/api/v1/orders/`)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/v1/orders/` | Authenticated | List user's orders (Admin sees all) |
| `POST` | `/api/v1/orders/` | Authenticated | Create order from current cart (`{address_id}`) |
| `GET` | `/api/v1/orders/{id}/` | Authenticated | Get order details & items |
| `POST` | `/api/v1/orders/{id}/cancel/` | Authenticated | Cancel a `PENDING` order & restore stock |
| `PATCH` | `/api/v1/orders/{id}/status/` | Admin | Update fulfillment status (`PROCESSING`, `SHIPPED`, `DELIVERED`) |

---

## 5. Payments — Razorpay (`/api/v1/payments/`)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/v1/payments/create-order/` | Authenticated | Create Razorpay order for an existing `PENDING` order (`{order_id}`) |
| `POST` | `/api/v1/payments/verify/` | Authenticated | Verify Razorpay payment signature (`{razorpay_order_id, razorpay_payment_id, razorpay_signature}`) |
| `POST` | `/api/v1/payments/webhook/` | Public (Signed) | Razorpay server-to-server webhook verified via `X-Razorpay-Signature` |

---

## 6. Documentation & Health

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/schema/` | Public | OpenAPI 3.0 JSON/YAML schema |
| `GET` | `/api/docs/` | Public | Swagger UI interactive documentation |
| `GET` | `/api/redoc/` | Public | ReDoc API documentation |
