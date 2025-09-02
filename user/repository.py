from typing import Optional
from user.schemas import TelegramUserSchema
from .models import User
from django.db import transaction
from mysite.redisutils import redis_utils
from mysite.repository import Repository
from typing import List, Optional


class UserRepository(Repository):
    def __init__(self) -> None:
        self.model = User
    
    def get_or_create_balances(self, user_id: int, is_create=False):
        if is_create:
            coins, experience, energy, coins_per_click, maxenergy = redis_utils.init_user_state(user_id)
        else:
            coins, experience, energy, coins_per_click, maxenergy = redis_utils.get_user_state(user_id)
        refills_made = redis_utils.get_refills_made(user_id)
        balances = {
                    "coins": coins,
                    "experience": experience,
                    "energy": energy,
                    "coins_per_click":coins_per_click,
                    "maxenergy":maxenergy,
                    "refills_made":refills_made
                }
        return balances

    def create(self, telegram_data: TelegramUserSchema, invited_by_arg: Optional[int|str] = None):
        user = User.objects.create(
            id = telegram_data.id,
            name = telegram_data.name,
            username = telegram_data.username,
            is_premium = telegram_data.is_premium,
            photo_url = telegram_data.photo_url)
        user.save()
        self._give_default_skin(user.id)
        
        balances = self.get_or_create_balances(user.id, is_create=True)
        return user, balances
    
    def _give_default_skin(self, user_id):
        from booster.models import ShopItem
        from booster.repository import shop_item_repository
        
        default_skin: ShopItem = shop_item_repository.get_by_params(price = 0)
        
        shop_item_repository.create_user_item(user_id, default_skin.id)
        return default_skin
        
user_repository = UserRepository()