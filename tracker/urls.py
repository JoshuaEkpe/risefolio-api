from django.urls import path
from . import views



urlpatterns = [
    path('categories/', views.CategoryListCreate.as_view()),
    path('transactions/', views.TransactionListCreate.as_view()),
    path('transactions/<int:pk>/', views.TransactionRetriveUpdateDestroy.as_view()),
    path('categories/<int:pk>/', views. CategoryRetriveUpdateDestroy.as_view()),

]