from django.shortcuts import render
from .serializers import CategorySerializer, TransactionSerializer
from rest_framework import mixins, generics
from .models import Category, Transaction
from rest_framework.permissions import IsAuthenticated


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
        return Transaction.objects.filter(user=self.request.user)
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return self.list(request)

    def post(self, request):
        return self.create(request)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)