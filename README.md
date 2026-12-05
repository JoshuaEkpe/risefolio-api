# Risefolio API

Backend for Risefolio, a personal finance tracker where users record income and expenses, group them by category, and see a summary.

## Tech
- Python, Django 6.1
- Django REST Framework
- PostgreSQL
- JWT authentication (Simple JWT)

## Run it
1. Create a virtual environment and install the packages:
   `pip install -r requirements.txt`
2. Create a PostgreSQL database named `risefolio`.
3. Copy `.env.example` to `.env` and fill in `SECRET_KEY`, `DEBUG` and `DB_PASSWORD`.
4. Create the database tables:
   `python manage.py migrate`
5. Start the server:
   `python manage.py runserver`

## Endpoints
All endpoints except register and login need the header `Authorization: Bearer <access token>`.

| Method | URL | What it does |
|--------|-----|--------------|
| POST | `/api/auth/register/` | Create a new user |
| POST | `/api/auth/login/` | Get access and refresh tokens |
| POST | `/api/auth/refresh/` | Get a new access token |
| GET | `/api/categories/` | List your categories |
| POST | `/api/categories/` | Create a category |
| GET, PUT, PATCH, DELETE | `/api/categories/<id>/` | View, update or delete one category |
| GET | `/api/transactions/` | List your transactions (paginated) |
| POST | `/api/transactions/` | Create a transaction |
| GET, PUT, PATCH, DELETE | `/api/transactions/<id>/` | View, update or delete one transaction |
| GET | `/api/summary/` | Total income, total expenses, balance and spending by category |

Transaction filters: `?type=INCOME`, `?category=<id>`, `?date_from=YYYY-MM-DD`, `?date_to=YYYY-MM-DD`. They can be combined.

## Tests
`python manage.py test`