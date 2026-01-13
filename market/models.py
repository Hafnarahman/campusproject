import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta

class User(AbstractUser):
    college_id = models.CharField(max_length=20, unique=True)
    dept = models.CharField(max_length=100)

    def __str__(self):
        return self.username

User = get_user_model()

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email = models.EmailField(blank=True, null=True)
    department = models.CharField(max_length=50, blank=True, null=True)
    profile_pic = models.ImageField(upload_to="profiles/", default="profiles/default.png")
   
    def __str__(self):
        return self.user.username
    
    @receiver(post_save, sender=User)
    def create_profile(sender, instance, created, **kwargs):
        if created:
            Profile.objects.create(user=instance)


class Product(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def subtotal(self):
        return float(self.product.price) * self.quantity 

    def __str__(self):
        return f"{self.product.name} - {self.user.username}"


class Order(models.Model):
    order_id = models.CharField(max_length=20, unique=True, blank=True)
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="buyer_orders")
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name="seller_orders")
    product_name = models.CharField(max_length=200)  
    product_price = models.DecimalField(max_digits=10, decimal_places=2)  # use DecimalField
    product_image = models.ImageField(upload_to='order_products/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    seen = models.BooleanField(default=False)
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    is_paid = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.order_id:
            self.order_id = "ORD-" + str(uuid.uuid4()).split("-")[0].upper()
        super().save(*args, **kwargs)


    

class Notification(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_seen = models.BooleanField(default=False)




