from rest_framework import serializers
from .models import Category, Transaction



class CategorySerializer(serializers.ModelSerializer):
    class  Meta:
        model = Category
        fields = ['id', 'name']


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['id', 'category', 'type', 'amount', 'date', 'description']
    
    def validate_category(self, value):
        user = self.context['request'].user
        if value.user != user:
            raise serializers.ValidationError("You don't have access to this category.")
        return value