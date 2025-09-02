import math
from re import S
from typing import List
from django.http import JsonResponse
from django.shortcuts import render
from requests import Response
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.viewsets import ViewSet
from django.db import transaction
from .serializers import BoosterSerializer, ShopItemSerializer, UserBoosterSerializer
from mysite.redisutils import redis_utils

from .models import BoosterItem, ShopItem, UserBooster
from .repository import booster_repository, shop_item_repository
from mysite.utils import with_query_params, with_user
from user.models import User

# Create your views here.
class BoosterViewSet(ViewSet):
    permission_classes = [AllowAny]
    
    @action(methods=['get'], detail=False, url_path='boosters', url_name='boosters')
    @with_user(prefetch=["boosters"])
    async def get_boosters(self, request: Request, user: User):
        user_boosters: List[UserBooster] = user.boosters.all()
        owned_boosters_ids = [user_booster.booster_id for user_booster in user_boosters]
        all_booster_items: List[BoosterItem] = shop_item_repository.get_by_params(return_list=True)
        boosters_resp = []
        for booster in all_booster_items:
            boosters_resp.append(BoosterSerializer(booster, level=owned_boosters_ids.count(booster.id)).data)
        return JsonResponse(boosters_resp)
    
    @action(methods=['post'], detail=False, url_path='buy-booster', url_name='buy-booster')
    @with_query_params()
    @with_user(prefetch=["boosters"])
    async def buy_booster(self, request: Request, user: User, booster_id:int):     
        user_boosters: List[UserBooster] = user.boosters.all()
        coins = redis_utils.get_user_coins(user.id)
        owned_boosters_ids = [user_booster.booster_id for user_booster in user_boosters]
        booster_item = booster_repository.get_by_params(id = booster_id)
        if not booster_item:
            return Response(exception=True, status=404)
        level_of_booster = owned_boosters_ids.count(booster_item.id)
        price = int(booster_item.price) * math.pow(2, level_of_booster)
        if coins >= price:
            with transaction.atomic():
                extra_info, coins, user_booster_item  = booster_repository.buy_booster(user, booster_item, coins, price)
                coins_per_click = extra_info.get("coins_per_click")
                maxenergy = extra_info.get("maxenergy")
                booster_response = BoosterSerializer(
                    booster_item, is_equipped=True, level=level_of_booster+1
                ).data

                return JsonResponse({
                    "user_booster_item":booster_response,
                    "coins_per_click":coins_per_click,
                    "maxenergy":maxenergy
                })
        return Response(exception=True, status=400)
    
    @action(methods=['get'], detail=False, url_path='shop-items', url_name='shop-items')
    @with_user(prefetch=["user_shop_items"])
    def get_shop_items(self, request: Request, user: User):
        user_shop_items = user.user_shop_items.all()
        owned_skin_ids = [skin.shop_item_id for skin in user_shop_items]
        equipped_skin_ids = [skin.shop_item_id for skin in user_shop_items if skin.is_equipped]
        all_shop_items = shop_item_repository.get_by_params(return_list=True)
        resp = []
        for shop_item in all_shop_items:
            resp.append(
                ShopItemSerializer(shop_item, is_owned = shop_item.id in owned_skin_ids, is_equipped = shop_item.id in equipped_skin_ids).data   
            )
        return JsonResponse(
            resp
        )
    
    
    @action(methods=['post'], detail=False, url_path='buy-shop-item', url_name='buy-shop-item')
    @with_query_params()
    @with_user(prefetch=["user_shop_items"])
    async def buy_shop_item(self, request: Request, user: User, shop_item_id:int):   
        with transaction.atomic():
            user_shop_items = user.user_shop_items.all()
            owned_skin_ids = [skin.shop_item_id for skin in user_shop_items]
            if shop_item_id in owned_skin_ids:
                return Response(exception=True, )

            equipped_skin_ids = [skin.shop_item_id for skin in user_shop_items if skin.is_equipped]
            shop_item: ShopItem = shop_item_repository.get_by_params(id = shop_item_id)
            