from django.shortcuts import render
from .serializers import CategorySerializer, TransactionSerializer, RegisterSerializer
from rest_framework import mixins, generics
from .models import Category, Transaction
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import serializers
from django.db.models import ProtectedError
from django.contrib.auth import get_user_model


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