from django.db import models
from django.contrib.auth.models import User
import uuid
from inventory.models import Ingredients  # To use in RecipeIngredient

# Meal or Recipe offered by the restaurant
class Recipe(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.BooleanField(default=False)
    ingredients = models.ManyToManyField(Ingredients, through='RecipeIngredient')
    
    def __str__(self):
        return self.name

# Customer Order (when someone places an order)
class Order(models.Model):
    customer_name = models.CharField(max_length=100, blank=True, null=True)
    order_time = models.DateTimeField(auto_now_add=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Order #{self.id} - {self.order_time.strftime('%Y-%m-%d %H:%M')}"

# Specific items in each order (one order can have many recipes)
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.recipe.name} x {self.quantity}"

# Order Ticket (used when customer picks up their food)
class OrderTicket(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='ticket')
    ticket_code = models.CharField(max_length=20, unique=True, default=uuid.uuid4)
    printed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Ticket {self.ticket_code} for Order #{self.order.id}"

class Profile(models.Model):
    ROLE_CHOICES = [
        ('waiter', 'Waiter'),
        ('cashier', 'Cashier'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username} - {self.role}"
#Creating order
class CreateOrder(models.Model):
    recipes = models.ManyToManyField(Recipe)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    cashier = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    payment_confirmed = models.BooleanField(default=False)

    def __str__(self):
        return f"Order #{self.id} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    ingredient = models.ForeignKey(Ingredients, on_delete=models.CASCADE)
    quantity_used = models.DecimalField(max_digits=10, decimal_places=2)  # amount used for that recipe
    unit = models.CharField(max_length=50)  # unit for the quantity used (can differ from stock unit if needed)

    def __str__(self):
        return f"{self.quantity_used} {self.unit} of {self.ingredient.name} for {self.recipe.name}"

