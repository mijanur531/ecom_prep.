# 🛍️ ShopNest – Django eCommerce Project

A full-featured Django eCommerce application with shopping cart, wishlist,
order management, Stripe payments, product reviews, and a responsive Bootstrap 5 UI.

---

## 📁 Project Structure

```
ecommerce_project/
├── manage.py
├── .env.example
├── requirements.txt
│
├── ecommerce_project/        ← Django project config
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── accounts/                 ← User auth, profiles, addresses
├── products/                 ← Products, categories, brands, variants
├── cart/                     ← Session + user cart
├── wishlist/                 ← Per-user wishlist
├── orders/                   ← Checkout, order management, coupons
├── payments/                 ← Stripe integration, refunds
├── reviews/                  ← Product ratings & reviews
│
├── templates/                ← All HTML templates
├── static/                   ← CSS, JS, images
└── media/                    ← User-uploaded files
```

---

## ✨ Features

| Feature | Details |
|---|---|
| **Authentication** | Register, Login, Logout, Profile edit, Password change |
| **Product Catalog** | Categories, Brands, Variants (Size/Color), Image gallery |
| **Search & Filter** | Full-text search, filter by category, brand, price, stock |
| **Shopping Cart** | Session cart for guests, persistent cart for logged-in users |
| **Wishlist** | Add/remove products, move to cart |
| **Checkout** | Multi-address, coupon codes, order notes |
| **Orders** | Status tracking, cancel orders, order history |
| **Payments** | Stripe card payments (test mode) + Cash on Delivery |
| **Refunds** | Customer refund requests via Stripe API |
| **Reviews** | Star ratings, review images, verified purchase badge, helpful votes |
| **Admin Panel** | Full Django admin with inline editing for all models |
| **Responsive UI** | Bootstrap 5, mobile-first design |

---

## 🚀 Quick Start

### 1. Clone & set up virtual environment

```bash
git clone <your-repo-url>
cd ecommerce_project
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env and fill in your SECRET_KEY, Stripe keys, etc.
```

### 4. Run database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create a superuser

```bash
python manage.py createsuperuser
```

### 6. Load sample data (optional)

```bash
python manage.py loaddata fixtures/sample_data.json
```

### 7. Collect static files

```bash
python manage.py collectstatic
```

### 8. Start the development server

```bash
python manage.py runserver
```

Visit **http://127.0.0.1:8000** in your browser.
Admin panel: **http://127.0.0.1:8000/admin**

---

## 💳 Stripe Test Cards

| Card Number | Result |
|---|---|
| `4242 4242 4242 4242` | Successful payment |
| `4000 0000 0000 0002` | Card declined |
| `4000 0025 0000 3155` | 3D Secure required |

Use any future expiry date, any 3-digit CVC, any postal code.

---

## 🗄️ Key Models

### Products App
- **Category** – Hierarchical (parent/child subcategories)
- **Brand** – Product brands with logo
- **Product** – Full product with SKU, pricing, stock, SEO fields
- **ProductImage** – Multiple images per product, main image flag
- **ProductVariant** – Size, Color, etc. with per-variant stock & price modifier

### Orders App
- **Order** – Snapshot of address + full pricing breakdown
- **OrderItem** – Snapshot of product details at time of purchase
- **OrderStatusHistory** – Full audit trail of status changes
- **Coupon** – Percentage or fixed-amount discount codes

### Payments App
- **Payment** – Stripe PaymentIntent tracking + COD support
- **Refund** – Customer refund request workflow

---

## 🔧 Configuration Reference

| Setting | Description |
|---|---|
| `SECRET_KEY` | Django secret key (generate a new one for production) |
| `DEBUG` | `True` for development, `False` for production |
| `STRIPE_PUBLIC_KEY` | Stripe publishable key (starts with `pk_`) |
| `STRIPE_SECRET_KEY` | Stripe secret key (starts with `sk_`) |
| `STRIPE_WEBHOOK_SECRET` | Stripe webhook signing secret (starts with `whsec_`) |
| `EMAIL_BACKEND` | Use console backend for dev, SMTP for production |

---

## 🧪 Running Tests

```bash
python manage.py test
```

---

## 🌐 Production Deployment Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Set a strong, unique `SECRET_KEY`
- [ ] Add your domain to `ALLOWED_HOSTS`
- [ ] Switch to PostgreSQL: `pip install psycopg2-binary`
- [ ] Run `python manage.py collectstatic`
- [ ] Set up proper `EMAIL_BACKEND` with SMTP credentials
- [ ] Configure Stripe live keys (replace `pk_test_` / `sk_test_` with `pk_live_` / `sk_live_`)
- [ ] Set up a Stripe webhook endpoint pointing to `/payments/api/webhook/`
- [ ] Serve media files via a CDN or object storage (e.g. AWS S3)
- [ ] Use a production WSGI server (Gunicorn, uWSGI)
- [ ] Set up SSL/HTTPS

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `Django 4.2` | Core web framework |
| `Pillow` | Image processing for product/profile images |
| `stripe` | Payment processing |
| `django-crispy-forms` + `crispy-bootstrap5` | Beautiful form rendering |
| `python-decouple` | `.env` file configuration |
| `whitenoise` | Static file serving |

---

## 📄 License

MIT License — free to use for personal and commercial projects.
