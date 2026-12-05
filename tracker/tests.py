from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from .models import Category, Transaction

User = get_user_model()

class TransactionTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="pass12345")
        self.client.force_authenticate(user=self.user)

    def test_list_transactions_empty(self):
        response = self.client.get("/api/transactions/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)

    def test_create_transaction(self):
        category = Category.objects.create(name="Food", user=self.user)
        data = {
            "category": category.id,
            "type": "EXPENSE",
            "amount": "2500.00",
            "date": "2026-12-05",
            "note": "Lunch",
        }
        response = self.client.post("/api/transactions/", data, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Transaction.objects.count(), 1)

    def test_cannot_see_other_users_transactions(self):
        other = User.objects.create_user(username="other", password="pass12345")
        category = Category.objects.create(name="Rent", user=other)
        Transaction.objects.create(
            user=other,
            category=category,
            type="EXPENSE",
            amount="1000.00",
            date="2026-12-05",
            note="Not yours",
        )
        response = self.client.get("/api/transactions/")
        self.assertEqual(response.data["count"], 0)

    def test_anonymous_is_rejected(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/transactions/")
        self.assertEqual(response.status_code, 401)


    def test_filter_by_type(self):
        category = Category.objects.create(name="bag", user=self.user)
        Transaction.objects.create(
            user=self.user,
            category=category,
            type="INCOME",
            amount="2000.00",
            date="2026-12-05",
            note="Sold a bag",
        )
        Transaction.objects.create(
            user=self.user,
            category=category,
            type="EXPENSE",
            amount="500.00",
            date="2026-12-05",
            note="Dinner"
        )

        response = self.client.get("/api/transactions/?type=INCOME")
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["type"], "INCOME")

    def test_summary_balance(self):
        category = Category.objects.create(name="shoe", user=self.user)
        Transaction.objects.create(
            user=self.user,
            category=category,
            type="INCOME",
            amount="10000.00",
            date="2026-12-05",
            note="Sold a shoe",
        )

        Transaction.objects.create(
            user=self.user,
            category=category,
            type="EXPENSE",
            amount="3000.00",
            date="2026-12-05",
            note="Bought a bag",
        )
        response = self.client.get("/api/summary/")
        self.assertEqual(response.data["total_income"], "10000.00")
        self.assertEqual(response.data["total_expenses"], "3000.00")
        self.assertEqual(response.data["balance"], "7000.00")

    def test_register_rejects_weak_password(self):
        self.client.force_authenticate(user=None)
        data = {"username": "weakling", "password": "1"}
        response = self.client.post("/api/auth/register/", data, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(User.objects.filter(username="weakling").count(), 0)