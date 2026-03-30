from django.db import models
from django.contrib.postgres.fields import ArrayField

class Task(models.Model):
    """Model for managing parsing tasks"""
    url = models.URLField(max_length=1000, null=True)
    
    # Статуси: New, Processing, Done, Error
    status = models.CharField(
        max_length=50, 
        default="New", 
        null=True,
    )
    
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    def __str__(self):
        return f"Task [{self.status}]: {self.url}"



class Phone(models.Model):
    """Model for storing parsed phone data"""
    
    full_name = models.CharField(max_length=500, null=True)
    manufacturer = models.CharField(max_length=100, null=True)
    price_regular = models.CharField(max_length=100, null=True)
    price_promo = models.CharField(max_length=100, null=True)
    color = models.CharField(max_length=100, null=True)
    memory_capacity = models.CharField(max_length=50, null=True)

    product_code = models.CharField(max_length=100, null=True)
    reviews_count = models.CharField(max_length=50, null=True)
    screen_diagonal = models.CharField(max_length=100, null=True)
    display_resolution = models.CharField(max_length=100, null=True)

    photos = ArrayField(models.URLField(max_length=1000, null=True), null=True)
    specifications = models.JSONField(default=dict, null=True, blank=True)

    link = models.URLField(max_length=1000, null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    def __str__(self):
        return f"{self.manufacturer} {self.full_name}" if self.full_name else "Unknown Phone"