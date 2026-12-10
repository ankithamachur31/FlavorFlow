# 🍽️ FlavorFlow

### Hungry, but can't decide? Just ask. 🤖

> *"Something spicy under ₹300"*

Type that to **FlavorBot** and it suggests dishes from the restaurant's own menu. Add one to your cart, pay, and track it in your orders.

FlavorFlow is a food ordering and delivery web application built with Django.

### 👉 [Try the live demo](https://ankithh.pythonanywhere.com)

## Features

**Customers**
- Sign up and sign in
- Browse restaurants and menus
- Search, filter (veg / non-veg, price) and sort dishes
- Add dishes to a cart and change quantities
- Pay online with Razorpay (test mode)
- View paid order history
- Ask **FlavorBot**, an AI assistant, for dish suggestions

**Admin**
- Add, update and delete restaurants
- Add menu items with price, description, image and veg / non-veg type

## Tech Stack

| Part | Technology |
|---|---|
| Backend | Python, Django 6.1 |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript, Django templates |
| Payments | Razorpay |
| AI assistant | Google Gemini API |
| Hosting | PythonAnywhere |

## How It Works

- **Payments:** the server creates a Razorpay order and saves the items being charged. The order is marked paid only after the payment signature is verified.
- **FlavorBot:** only the question and the restaurant's menu are sent to Gemini. Gemini returns dish IDs, and names and prices are read from the database.

## Run Locally

Requires Python 3.12 or newer.

```bash
git clone <your-repository-url>
cd <repository-folder>
python -m venv myenv
myenv\Scripts\activate          # macOS/Linux: source myenv/bin/activate
pip install django==6.1.4 razorpay==2.0.1 google-genai==3.9.0 whitenoise setuptools
python manage.py migrate
```

Set the environment variables (PowerShell shown):

```powershell
$env:RAZORPAY_KEY_ID="your-test-key-id"
$env:RAZORPAY_KEY_SECRET="your-test-key-secret"
$env:GEMINI_API_KEY="your-gemini-key"
```

Create the admin account (you will be asked for a password):

```bash
python manage.py shell -c "from getpass import getpass; from django.contrib.auth.hashers import make_password; from delivery.models import Customer; Customer.objects.create(username='admin', password=make_password(getpass()), email='admin@example.com', mobile='0000000000', address='-')"
```

Start the server:

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000

## Environment Variables

| Variable | Purpose |
|---|---|
| `RAZORPAY_KEY_ID` | Razorpay key ID |
| `RAZORPAY_KEY_SECRET` | Razorpay key secret |
| `GEMINI_API_KEY` | Enables FlavorBot |
| `GEMINI_MODEL` | Optional, to use a different Gemini model |
| `SECRET_KEY` | Django secret key (required in production) |
| `DEBUG` | Set to `False` in production |

## Test Payments

Use Razorpay test keys. At checkout, choose **Netbanking**, pick any bank and click **Success**. No real money is charged.

## Disclaimer

This is a student portfolio project. It is not affiliated with or endorsed by any restaurant or brand shown.

## Author

Ankith Amachur
