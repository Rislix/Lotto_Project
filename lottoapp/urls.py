from django.urls import path
from . import views

urlpatterns = [
    # 사용자 URL
    path('', views.home, name='home'),
    path('buy/', views.purchase_ticket, name='ticket'),
    path('results/<int:ticket_id>/', views.my_results, name='my_results'),
    path('search/', views.search_results, name='search_results'),

    # 관리자 URL
    path('dashboard/', views.admin_dashboard, name='admin'),
    path('draw/', views.draw_winning_numbers, name='draw_winning_numbers'),
]