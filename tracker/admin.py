from django.contrib import admin
from .models import Category, Transaction

class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user')
    list_filter = ('user',)

class TransactionAdmin(admin.ModelAdmin):
    list_display = ('description', 'date', 'amount', 'category', 'user')
    list_filter = ('user',)

admin.site.register(Category, CategoryAdmin)
admin.site.register(Transaction, TransactionAdmin)