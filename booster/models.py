from django.db import models

from user.models import User

# Create your models here.
class BoosterItem(models.Model):
    id = models.BigAutoField(primary_key=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    name = models.CharField(max_length=255)

class UserBooster(models.Model):
    id = models.BigAutoField(primary_key=True)
    is_equipped = models.BooleanField(default=True)

    owner = models.ForeignKey(
        User,
        models.CASCADE,
        "boosters"
    )
    booster = models.ForeignKey(
        BoosterItem,
        models.CASCADE,
        'user_boosters'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
class ShopItem(models.Model):
    id = models.BigAutoField(primary_key=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    name = models.CharField(max_length=255)
    coins = models.IntegerField()
    photo_url = models.CharField(blank=True)

class UserShopItem(models.Model):
    id = models.BigAutoField(primary_key=True)

    is_equipped = models.BooleanField(default=True)
    owner = models.ForeignKey(
        User,
        models.CASCADE,
        "shop_items"
    )
    shop_item = models.ForeignKey(
        ShopItem,
        models.CASCADE,
        'user_shop_items'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    