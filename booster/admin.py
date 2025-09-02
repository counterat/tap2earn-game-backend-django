from django.contrib import admin
from .models import UserShopItem, UserBooster, BoosterItem, ShopItem
# Register your models here.

for model in [UserShopItem, UserBooster, BoosterItem, ShopItem]:
    class ModelAdmin(admin.ModelAdmin):
        pass
    admin.site.register(model, ModelAdmin)
