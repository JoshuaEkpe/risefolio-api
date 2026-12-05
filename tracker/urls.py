from django.urls import path
from . import views
from rest_framework_simplejwt.views import (TokenObtainPairView, TokenRefreshView)
from .views import RegisterView

urlpatterns = [
    path('categories/', views.CategoryListCreate.as_view()),
    path('transactions/', views.TransactionListCreate.as_view()),
    path('transactions/<int:pk>/', views.TransactionRetriveUpdateDestroy.as_view()),
    path('categories/<int:pk>/', views. CategoryRetriveUpdateDestroy.as_view()),
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('summary/', views.SummaryView.as_view(), name='summary'),
]