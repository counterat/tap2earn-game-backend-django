from mysite.redisutils import redis_utils
from user.models import User
from .models import ShopItem, BoosterItem, UserBooster, UserShopItem
from mysite.repository import Repository
from typing import List, Optional

class BoosterRepository(Repository):
    def __init__(self) -> None:
        self.model = BoosterItem
        self.user_model = UserBooster
        
    def get_by_params(self, joins:Optional[List[str]]=None, prefetch:Optional[List[str]]=None, is_user_modal = False, return_list=False, **kwargs):
        model = self.model if not is_user_modal else self.user_model
        qs = model.objects
        
        if joins:
            qs = qs.select_related(*joins)  # только для FK / OneToOne

        if prefetch:
            qs = qs.prefetch_related(*prefetch)
        
        response = qs.filter(**kwargs)
        if return_list:
            return response.all()
        return response.first()
    
    def buy_booster(self, user: User, booster: BoosterItem, coins: int, price: int):
        coins = redis_utils.decrement_coins(user.id, price)
        user_booster_item = self.user_model.objects.create(
            booster_id=booster.id,
            user_id=user.id,
            is_equipped=True
        )
        user_booster_item.save()
        
        extra_info = {}
        if booster.name == 'multitap':
            coins_per_click = redis_utils.increment_coins_per_click(user.id, 1)
            extra_info['coins_per_click'] = coins_per_click
            
        elif booster.name == 'tapbot':
            tapbot = redis_utils.get_tapbot(user.id)
            if not tapbot:
                redis_utils.create_tapbot(user.id)
            
        elif booster.name == "maxenergy":
            maxenergy = redis_utils.increment_maxenergy(user.id, 500)
            extra_info['maxenergy'] = maxenergy
            

        return extra_info, coins, user_booster_item
            
        
        

booster_repository = BoosterRepository()

class ShopItemRepository:
    def __init__(self) -> None:
        self.model = ShopItem
        self.user_model = UserShopItem
        
    def get_by_params(self, joins:Optional[List[str]]=None, prefetch:Optional[List[str]]=None, is_user_modal = False, return_list=False, **kwargs):
        model = self.model if not is_user_modal else self.user_model
        qs = model.objects
        
        if joins:
            qs = qs.select_related(*joins)  # только для FK / OneToOne

        if prefetch:
            qs = qs.prefetch_related(*prefetch)
        
        response = qs.filter(**kwargs)
        if return_list:
            return response.all()
        return response.first()

    def create_user_item(self, user_id:int, shop_item_id):
        object = self.user_model(owner_id = user_id, shop_item_id = shop_item_id)
        object.save()
        return object


    
shop_item_repository = ShopItemRepository()