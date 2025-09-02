from rest_framework import serializers, viewsets

from .models import BoosterItem, ShopItem, UserBooster, UserShopItem

class BoosterSerializer(serializers.ModelSerializer):
    class Meta:
        model = BoosterItem
        fields: ["price", "id", "name", "is_equipped", "level"]
        
class UserBoosterSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserBooster
        fields: [
            "id",
            "price",
            "name",
            "coins",
            "photo_url",
            "booster_id"
        ]
        
class ShopItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShopItem
        fields: [
            "id",
            "user_id",
            "shop_item_id",
            "is_equipped",
            "created_at",
            "is_owned"
        ]
        
class UserShopItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserShopItem
        fields: [
            "id",
            "user_id",
            "shop_item_id",
            "is_equipped",
            "created_at",
            "is_owned"
        ]