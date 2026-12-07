
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_page, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_page, name='logout'),
    path('balance/', views.view_balance, name='view_balance'),
    path('deposit/', views.deposit_money, name='deposit'),
    path('withdraw/', views.withdraw_money, name='withdraw'),
    path('transactions/', views.transaction_history, name='transaction_history'),
]