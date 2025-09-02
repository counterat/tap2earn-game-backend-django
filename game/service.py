
import asyncio
from mysite.settings import ENERGY_REFILLS
from user.repository import user_repository
from mysite.redisutils import redis_utils
from user.models import User
from asgiref.sync import sync_to_async, async_to_sync
from channels.layers import get_channel_layer


class GameRepository:
    
    @staticmethod
    async def tap_handler(user:User, clicks: int, phrase:str):
        if clicks > 20:
            raise Exception("Too many clicks at once")
        is_valid_phrase = await sync_to_async(redis_utils.is_valid_phrase)(user_id=user.id, phrase=phrase)
        if not is_valid_phrase:
            raise Exception()
        is_human_clicking = await sync_to_async(redis_utils.is_human_clicking)(user.id)
        if is_human_clicking:
            energy, coins, exp, coins_per_click = await sync_to_async(redis_utils.change_state_by_clicks)(user.id, clicks)
            await sync_to_async(redis_utils.increment_clicked_today)(user.id, coins_per_click)
                
            return energy, coins, exp
        
    @staticmethod
    async def click_for_tapbots():
        all_tapbots = await sync_to_async(redis_utils.get_all_tapbots)()
        for user_id, coins_clicked in all_tapbots.items():
            coins_per_click = await sync_to_async(redis_utils.get_coins_per_click)(user_id)
            await sync_to_async(redis_utils.increment_tapbot)(user_id, coins_per_click*60)
            await sync_to_async(redis_utils.increment_tapped_by_tapbot)(user_id, coins_per_click*60)
            
    @staticmethod
    async def send_phrases():
        async def send_one(uid: int):
            # 2) Если redis_utils синхронный — оборачиваем
            phrase = await sync_to_async(redis_utils.generate_phrase_for_user)(uid)
            # 3) group_send — АСИНХРОННЫЙ вызов
            await channel_layer.group_send(
                f"player_{uid}",
                {
                    "type": "player.message",
                    "payload": {"eventname": "phrase", "phrase": phrase},
                },
            )
            
        user_ids = await sync_to_async(list)(
            User.objects.values_list("id", flat=True)
        )
        channel_layer = get_channel_layer()
        tasks = [send_one(uid) for uid in user_ids]
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        
    @staticmethod
    async def regenerate_energy():
        all_energy_rows = await sync_to_async(redis_utils.get_all_energy_rows)()
        for user_id, energy in all_energy_rows.items():
            maxenergy = await sync_to_async(redis_utils.get_maxenergy)(user_id)
            if energy < maxenergy:
                difference = maxenergy - energy
                if difference > ENERGY_REFILLS:
                    await sync_to_async(redis_utils.increment_energy)(user_id, ENERGY_REFILLS)
                else:
                    await sync_to_async(redis_utils.increment_energy)(user_id, difference)
            
    @staticmethod
    async def give_10_percents_of_income_to_invited_by():
        all_users_invited_by = await sync_to_async(redis_utils.get_all_users_invited_by)()
        for user_id, invited_by in all_users_invited_by.items():
            if invited_by:
                clicked_today = await sync_to_async(redis_utils.get_clicked_today)(user_id)
                if clicked_today:
                    tax = int(clicked_today * 0.1)
                    await sync_to_async(redis_utils.increment_coins)(invited_by, tax)
                    await sync_to_async(redis_utils.increment_clicked_today)(user_id, -clicked_today)