from django.contrib import admin
from .models import Recipe, Order, OrderItem, OrderTicket,RecipeIngredient

class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 1

class RecipeAdmin(admin.ModelAdmin):
    inlines = [RecipeIngredientInline]
    list_display = ('name', 'price')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1

class OrderAdmin(admin.ModelAdmin):
    inlines = [OrderItemInline]
    list_display = ('id', 'customer_name', 'order_time', 'total_price')

class OrderTicketAdmin(admin.ModelAdmin):
    list_display = ('ticket_code', 'order', 'printed_at')

admin.site.register(Recipe, RecipeAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderTicket, OrderTicketAdmin)
