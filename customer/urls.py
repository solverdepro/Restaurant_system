from django.urls import path
from .import views

urlpatterns = [
    path('',views.home, name='home'),
    path('add-recipe/', views.add_recipe, name='add_recipe'),
    path('delete-recipe/<int:recipe_id>/', views.delete_recipe, name='delete_recipe'),
    path('toggle-status/<int:recipe_id>/', views.toggle_status, name='toggle_status'),
    path('menu/', views.menu, name='menu'),
    path('available-recipes/', views.available_recipes_admin, name='available_recipes_admin'),
    path('register-user/', views.register_user, name='register_user'),
    path('process-order/', views.process_order, name='process_order'),
    path('ticket/<int:order_id>/', views.ticket, name='ticket'),
    path('report/', views.transaction_report, name='transaction_report'),
    path('cashier/dashboard/', views.cashier_dashboard, name='cashier_dashboard'),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),



]