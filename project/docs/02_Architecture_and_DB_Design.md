# Architecture & Database Design
## E-Commerce Backend API

**Version:** 1.0  
**Status:** Draft — Pending Review  

---

## 1. High-Level Architecture

The backend follows a **modular monolith** pattern using Django apps under `apps/`, exposed via versioned REST endpoints (`/api/v1/`) powered by Django REST Framework.

```
Client (Web / Mobile)
   │
   │  HTTPS + JWT (Authorization: Bearer <access_token>)
   ▼
Django + DRF API Gateway (/api/v1/)
   ├── apps/accounts   (Default User + JWT Auth + Addresses)
   ├── apps/catalog    (Categories + Products)
   ├── apps/cart       (Cart + CartItems)
   ├── apps/orders     (Orders + OrderItems)
   └── apps/payments   (Razorpay Order, Signature Verify, Webhook)
   │
   ├──► Database (SQLite Dev / PostgreSQL Prod)
   └──► Razorpay Payment Gateway API (External)
```

---

## 2. Project Directory Structure

```text
project/
├── docs/                                # SDLC Documentation
│   ├── 01_SRS_Requirements_Document.md
│   ├── 02_Architecture_and_DB_Design.md
│   └── 03_API_Specification.md
├── config/                              # Django Project Configuration
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py                      # Shared settings (DRF, SimpleJWT, Apps)
│   │   ├── dev.py                       # Development settings (DEBUG=True, SQLite)
│   │   └── prod.py                      # Production settings (Security headers, Postgres)
│   ├── urls.py                          # Root URL router (/api/v1/, /admin/, /api/docs/)
│   ├── wsgi.py
│   └── asgi.py
├── apps/                                # Domain Applications
│   ├── __init__.py
│   ├── accounts/                        # Auth, JWT, User Profile & Addresses
│   ├── catalog/                         # Categories & Products
│   ├── cart/                            # Shopping Cart & Cart Items
│   ├── orders/                          # Order Placement & Management
│   └── payments/                        # Razorpay Integration & Webhooks
├── tests/                               # Cross-app Integration & E2E Tests
│   └── __init__.py
├── .env.example                         # Template for environment variables
├── .gitignore                           # Git ignore rules for Python/Django
├── manage.py                            # Django CLI entry point (Created in Phase 2)
└── requirements.txt                     # Python package dependencies
```

---

## 3. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    AUTH_USER ||--o{ ADDRESS : "has"
    AUTH_USER ||--o| CART : "owns"
    AUTH_USER ||--o{ ORDER : "places"

    CATEGORY ||--o{ PRODUCT : "contains"
    PRODUCT ||--o{ CART_ITEM : "referenced_in"
    PRODUCT ||--o{ ORDER_ITEM : "snapshotted_in"

    CART ||--o{ CART_ITEM : "holds"
    ORDER ||--o{ ORDER_ITEM : "contains"
    ORDER ||--o{ PAYMENT : "paid_via"

    AUTH_USER {
        int id PK
        string username
        string email
        string password
        string first_name
        string last_name
        bool is_staff
    }

    ADDRESS {
        int id PK
        int user_id FK
        string full_name
        string phone
        string address_line_1
        string address_line_2
        string city
        string state
        string postal_code
        string country
        bool is_default
    }

    CATEGORY {
        int id PK
        string name
        string slug
        text description
        bool is_active
    }

    PRODUCT {
        int id PK
        int category_id FK
        string name
        string slug
        string sku
        text description
        decimal price
        int stock
        bool is_active
        datetime created_at
    }

    CART {
        int id PK
        int user_id FK
        datetime updated_at
    }

    CART_ITEM {
        int id PK
        int cart_id FK
        int product_id FK
        int quantity
    }

    ORDER {
        int id PK
        int user_id FK
        string order_number
        int shipping_address_id FK
        decimal total_amount
        string status
        datetime created_at
    }

    ORDER_ITEM {
        int id PK
        int order_id FK
        int product_id FK
        string product_name
        decimal unit_price
        int quantity
    }

    PAYMENT {
        int id PK
        int order_id FK
        string razorpay_order_id
        string razorpay_payment_id
        string razorpay_signature
        decimal amount
        string currency
        string status
        datetime created_at
    }
```

---

## 4. Razorpay Payment Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant API as Django DRF API
    participant DB as Database
    participant RZP as Razorpay API

    C->>API: POST /api/v1/orders/ (Checkout from Cart)
    API->>DB: Validate stock, create Order (PENDING), clear Cart
    API-->>C: 201 Created (order_id, total_amount)

    C->>API: POST /api/v1/payments/create-order/ {order_id}
    API->>RZP: client.order.create(amount_in_paise, currency="INR")
    RZP-->>API: {id: "order_rzp_123", ...}
    API->>DB: Save Payment (PENDING, razorpay_order_id)
    API-->>C: 200 OK (razorpay_order_id, key_id, amount)

    C->>RZP: Complete Payment via Razorpay Checkout UI
    RZP-->>C: {razorpay_order_id, razorpay_payment_id, razorpay_signature}

    C->>API: POST /api/v1/payments/verify/ (signature payload)
    API->>API: Verify HMAC-SHA256 signature
    API->>DB: Update Payment=SUCCESS, Order=PAID
    API-->>C: 200 OK (Payment Verified)
```
