from django.db import models

# Item that can be stored in the inventory
class Ingredients(models.Model):
    name = models.CharField(max_length=100)
    quantity = models.FloatField(max_length=20, blank=True, null=True)
    unit = models.CharField(max_length=50, help_text="e.g., kg, liters, pieces")


    def __str__(self):
        return f"{self.name} ({self.quantity} {self.unit})"
    
# Batches of stock added to the inventory
class InventoryBatch(models.Model):
    item = models.ForeignKey(Ingredients, on_delete=models.CASCADE, related_name='batches')
    quantity_added = models.FloatField()
    quantity_remaining = models.FloatField()
    date_added = models.DateField(auto_now_add=True)
    expire_date = models.DateField(help_text="The expiration date of this batch")

    def __str__(self):
        return f"{self.item.name} batch on {self.date_added} (Exp: {self.expire_date})"
