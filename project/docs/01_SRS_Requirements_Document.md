# Software Requirements Specification (SRS)
## E-Commerce Backend API

**Version:** 1.0  
**Status:** Draft — Pending Stakeholder Review & Approval  
**Tech Stack:** Python 3.13+, Django, Django REST Framework (DRF), SimpleJWT, Razorpay Python SDK  

---

## 1. Purpose & Scope
This document defines the functional, non-functional, security, and architectural requirements for an **E-Commerce Backend REST API**. The system enables customers to register/authenticate, browse products and categories, manage a shopping cart, place orders, and complete payments securely via **Razorpay**. Administrators can manage the product catalog, inventory, and order statuses.

---

## 2. Technology Stack & Core Constraints
| Component | Technology / Choice | Notes |
|---|---|---|
| Language | Python 3.13+ | Verified `Python 3.13.5` on target environment |
| Web Framework | Django 5.x + Django REST Framework (DRF) | RESTful API architecture |
| User Model | Django Default `User` (`django.contrib.auth.models.User`) | Per project requirement; extended via a `UserProfile` / `Address` model if needed without replacing `AUTH_USER_MODEL` |
| Authentication & Security | JWT (`djangorestframework-simplejwt`) | Access & Refresh tokens, token rotation/blacklisting |
| Payment Gateway | Razorpay (`razorpay` Python SDK) | Server-side Order creation, HMAC-SHA256 signature verification, and Webhook handling |
| Database | SQLite (Development) / PostgreSQL (Production-ready) | Configured via environment variables |
| API Documentation | `drf-spectacular` (OpenAPI 3 / Swagger UI / ReDoc) | Auto-generated interactive API docs |
| Environment Config | `python-decouple` or `django-environ` | `.env` based secrets management |

---

## 3. Functional Requirements

### 3.1 Authentication & User Management (`apps/accounts`)
- **FR-1.1:** Users can register with `username`, `email`, `password`, `first_name`, and `last_name` using Django's built-in `User` model.
- **FR-1.2:** Users can log in with credentials to receive a JWT `access` token and `refresh` token.
- **FR-1.3:** Users can refresh an expired `access` token using a valid `refresh` token.
- **FR-1.4:** Users can log out by blacklisting their `refresh` token.
- **FR-1.5:** Authenticated users can view and update their profile details and manage saved shipping addresses (`Address` model linked to `User`).

### 3.2 Product & Category Catalog (`apps/catalog`)
- **FR-2.1:** Public users can list and retrieve categories (with slug, name, description, active status).
- **FR-2.2:** Public users can list, search, filter (by category, price range, availability), and sort products.
- **FR-2.3:** Public users can retrieve detailed product information (name, slug, description, price, stock quantity, SKU, image URL/upload, active status).
- **FR-2.4:** Only Admin/Staff users (`IsAdminUser`) can create, update, or delete categories and products.

### 3.3 Shopping Cart (`apps/cart`)
- **FR-3.1:** Authenticated users have a persistent shopping cart (`Cart` linked 1-to-1 with `User`).
- **FR-3.2:** Users can view their cart items, unit prices, item subtotals, and total cart amount.
- **FR-3.3:** Users can add a product to the cart (validating product availability and stock).
- **FR-3.4:** Users can update item quantities or remove items from the cart.
- **FR-3.5:** Users can clear their entire cart.

### 3.4 Orders & Checkout (`apps/orders`)
- **FR-4.1:** Authenticated users can place an order from their current cart, providing a shipping address.
- **FR-4.2:** Order creation runs inside an atomic database transaction (`transaction.atomic()`):
  - Validates stock for every item.
  - Snapshots product price and title into `OrderItem` (so future price changes do not alter past orders).
  - Deducts stock or reserves inventory.
  - Clears the user's cart upon successful order creation.
- **FR-4.3:** Users can view their order history and single order details (including payment status and order status: `PENDING`, `PAID`, `PROCESSING`, `SHIPPED`, `DELIVERED`, `CANCELLED`).
- **FR-4.4:** Users can cancel a `PENDING` order (restoring stock). Admin users can update order fulfillment statuses.

### 3.5 Payment Integration — Razorpay (`apps/payments`)
- **FR-5.1:** **Create Razorpay Order:** For a `PENDING` order belonging to the authenticated user, the backend calls Razorpay's Orders API (`amount` in paise, `currency="INR"`, `receipt=order_number`) and stores the returned `razorpay_order_id` in a `Payment` record.
- **FR-5.2:** **Verify Payment Signature:** After checkout on the client, the client sends `razorpay_order_id`, `razorpay_payment_id`, and `razorpay_signature`. The backend verifies the HMAC-SHA256 signature using `RAZORPAY_KEY_SECRET` (via `razorpay.Client.utility.verify_payment_signature`).
  - On success: marks `Payment` as `SUCCESS` and `Order` as `PAID`.
  - On failure: marks `Payment` as `FAILED` and returns HTTP 400.
- **FR-5.3:** **Razorpay Webhook:** An endpoint (`POST /api/v1/payments/webhook/`) verifies the `X-Razorpay-Signature` header against `RAZORPAY_WEBHOOK_SECRET` to handle asynchronous events (e.g., `payment.captured`, `payment.failed`) idempotently.

---

## 4. Non-Functional Requirements
- **NFR-1 Security:**
  - All sensitive endpoints require JWT Bearer authentication (`Authorization: Bearer <token>`).
  - Passwords hashed using Django's default PBKDF2 hasher.
  - Secrets (`SECRET_KEY`, `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`) stored strictly in environment variables (`.env`), never hardcoded.
  - Object-level permissions ensure users can only access/modify their own carts, addresses, orders, and payments.
- **NFR-2 Reliability & Data Integrity:**
  - Use `decimal.Decimal` for all monetary calculations (never `float`).
  - Use database transactions (`@transaction.atomic`) for order creation and payment confirmation.
- **NFR-3 Maintainability & API Standards:**
  - Consistent JSON error responses and standard HTTP status codes (`200`, `201`, `400`, `401`, `403`, `404`, `500`).
  - Pagination on all list endpoints (`PageNumberPagination`).
  - API versioning under `/api/v1/`.

---

## 5. SDLC Execution Plan (Gated by Review & Approval)

| Phase | Name | Deliverables | Gate |
|---|---|---|---|
| **Phase 1** | **Requirements & Structure** *(Current)* | SRS, Architecture & DB Design, API Spec, Project Directory Structure | User Review & Approval |
| **Phase 2** | **Environment & Core Setup** | Virtualenv, dependencies install, Django project (`config/`), split settings, `.env` | User Review & Approval |
| **Phase 3** | **Authentication & Accounts** | `accounts` app: Register, JWT Login/Refresh/Logout, Profile & Address CRUD + Tests | User Review & Approval |
| **Phase 4** | **Catalog & Shopping Cart** | `catalog` & `cart` apps: Category/Product APIs, Search/Filter, Cart CRUD + Tests | User Review & Approval |
| **Phase 5** | **Orders & Razorpay Payments** | `orders` & `payments` apps: Checkout, Razorpay Order/Verify/Webhook + Tests | User Review & Approval |
| **Phase 6** | **API Docs, QA & Hardening** | OpenAPI/Swagger UI, full test suite verification, security & lint check | Final Sign-off |
