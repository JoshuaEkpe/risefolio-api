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

