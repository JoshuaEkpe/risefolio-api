from django.shortcuts import render
from .serializers import CategorySerializer, TransactionSerializer, RegisterSerializer
from rest_framework import mixins, generics
from .models import Category, Transaction
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import serializers
from django.db.models import ProtectedError
from django.contrib.auth import get_user_model
import datetime
from django.db.models import Sum
from rest_framework.response import Response
from rest_framework.views import APIView
from decimal import Decimal


User = get_user_model()


class CategoryListCreate(mixins.ListModelMixin, mixins.CreateModelMixin, generics.GenericAPIView):
    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return self.list(request)

    def post(self, request):
        return self.create(request)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)



class TransactionListCreate(mixins.ListModelMixin, mixins.CreateModelMixin, generics.GenericAPIView):
    def get_queryset(self):
        queryset = Transaction.objects.filter(user=self.request.user)
        type_param = self.request.query_params.get('type')
        if type_param is not None:
            if type_param not in ("INCOME", "EXPENSE"):
                raise serializers.ValidationError("type must be INCOME or EXPENSE.")
            queryset = queryset.filter(type=type_param)

        category_param = self.request.query_params.get('category')
        if category_param is not None:
            if not category_param.isdigit():
                raise serializers.ValidationError("Category must be a number.")
            queryset = queryset.filter(category_id=category_param)
        date_from = self.request.query_params.get('date_from')
        if date_from is not None:
            try:
                datetime.date.fromisoformat(date_from)
            except ValueError:
                raise serializers.ValidationError("date_from must be in YYYY-MM-DD.")
            
            queryset = queryset.filter(date__gte=date_from)
        date_to = self.request.query_params.get('date_to')
        if date_to is not None:
            try:
                datetime.date.fromisoformat(date_to)
            except ValueError:
                raise serializers.ValidationError("date_to must be in YYYY-MM-DD.")
            
            queryset = queryset.filter(date__lte=date_to)
        return queryset.order_by("-date", "-id")
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return self.list(request)

    def post(self, request):
        return self.create(request)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TransactionRetriveUpdateDestroy(mixins.RetrieveModelMixin, mixins.UpdateModelMixin, mixins.DestroyModelMixin, generics.GenericAPIView):
    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        return self.retrieve(request, pk=pk)

    def put(self, request, pk):
        return self.update(request, pk=pk)

    def delete(self, request, pk):
        return self.destroy(request, pk=pk)

    def patch(self, request, pk):
        return self.partial_update(request, pk=pk)

class CategoryRetriveUpdateDestroy(mixins.RetrieveModelMixin, mixins.UpdateModelMixin, mixins.DestroyModelMixin, generics.GenericAPIView):
    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        return self.retrieve(request, pk=pk)

    def put(self, request, pk):
        return self.update(request, pk=pk)

    def delete(self, request, pk):
        return self.destroy(request, pk=pk)

    def patch(self, request, pk):
        return self.partial_update(request, pk=pk)

    def perform_destroy(self, instance):
        try:
            instance.delete()

        except ProtectedError:
            raise serializers.ValidationError("Cannot delete category because it is associated with existing transactions.")


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]



class SummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        transactions = Transaction.objects.filter(user=request.user)
        total_income  = transactions.filter(type='INCOME').aggregate(total=Sum("amount"))['total'] or Decimal("0")
        total_expenses = transactions.filter(type='EXPENSE').aggregate(total=Sum("amount"))['total'] or Decimal("0")
        balance = total_income - total_expenses
        by_category = (
            transactions.filter(type='EXPENSE')
            .values("category__name")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )

        result = []
        for item in by_category:
            result.append({
                "category": item["category__name"],
                "total": str(item["total"]),
            })
        return Response({
            "total_income": str(total_income),
            "total_expenses": str(total_expenses),
            "balance": str(balance),
            "by_category": result,
        })
    