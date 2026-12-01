# E-Commerce Backend API

A modular RESTful E-Commerce backend built with **Django 5**, **Django REST Framework**, **SimpleJWT** (using Django's default `User` model), and **Razorpay** payment integration.

## Documentation
- [SRS & Requirements](docs/01_SRS_Requirements_Document.md)
- [Architecture & Database Design](docs/02_Architecture_and_DB_Design.md)
- [REST API Specification](docs/03_API_Specification.md)

## Quick Start

1. **Activate the virtual environment**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

2. **Configure environment variables**
   Copy `.env.example` to `.env` and update `SECRET_KEY` and your Razorpay test keys:
   ```env
   RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxxxxxx
   RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxxxxxx
   RAZORPAY_WEBHOOK_SECRET=xxxxxxxxxxxxxxxxxxxxxxxx
   ```

3. **Apply migrations & start the server**
   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

4. **Explore Interactive API Docs**
   - Swagger UI: `http://127.0.0.1:8000/api/docs/`
   - ReDoc: `http://127.0.0.1:8000/api/redoc/`
   - Health Check: `http://127.0.0.1:8000/api/v1/health/`

## Running Tests
```powershell
python manage.py test -v 2
```
