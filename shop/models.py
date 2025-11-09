from django.db import models
from django.contrib.auth.models import User
import json 
from keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input
from keras.preprocessing import image as keras_image
import numpy as np
# Create your models here.
feature_model = MobileNetV2(weights='imagenet', include_top=False, pooling='avg')


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('phone', 'Phone'),
        ('laptop', 'Laptop'),
        ('tablet', 'Tablet'),
        ('accessory', 'Accessory'),
    ]

    SUBCATEGORY_CHOICES = [
        # Electronics
        ('Phones', 'Phones'),
        ('TVs', 'TVs'),
        ('Laptops', 'Laptops'),
        ('Irons', 'Irons'),
        ('Headphones', 'Headphones'),

        # Fashion
        ('Men Clothing', 'Men Clothing'),
        ('Women Clothing', 'Women Clothing'),
        ('Shoes', 'Shoes'),
    ]

    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='phone')
    subcategory = models.CharField(max_length=50, choices=SUBCATEGORY_CHOICES, blank=True, null=True)
    image = models.ImageField(upload_to='product_images/')
    feature_vector = models.TextField(blank=True, null=True)  # store as JSON

    def save(self, *args, **kwargs):
        # Compute feature vector if missing
        if self.image and not self.feature_vector:
            img = keras_image.load_img(self.image.path, target_size=(224, 224))
            x = keras_image.img_to_array(img)
            x = np.expand_dims(x, axis=0)
            x = preprocess_input(x)
            features = feature_model.predict(x)[0]
            self.feature_vector = json.dumps(features.tolist())

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.user.username}'s Cart"
    
    @property
    def total_price(self):
        return self.product.price * self.quantity


class Wishlist(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.user.username}'s Wishlist"


class Review(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    comment = models.TextField()
    rating = models.PositiveIntegerField(default=5)

    def __str__(self):
        return f"Review by {self.user.username}"