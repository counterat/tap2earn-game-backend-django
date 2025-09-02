from channels.generic.websocket import AsyncJsonWebsocketConsumer
import json
import traceback
from urllib.parse import parse_qs
from typing import Dict
from asgiref.sync import sync_to_async, async_to_sync
from .service import GameRepository
from user.schemas import TelegramUserSchema
from mysite.settings import BOT_TOKEN
from mysite.utils import validate_init_data
from user.repository import user_repository

class GameConsumer(AsyncJsonWebsocketConsumer):
    
    async def connect(self):
        
        query = parse_qs(self.scope.get("query_string", b"").decode())
        self.initdata = (query.get("initdata") or [None])[0]
        
        try:
            is_valid_initdata, tg_data = validate_init_data(self.initdata, BOT_TOKEN)
            if not self.initdata or not is_valid_initdata:
                raise Exception
            tg_data = TelegramUserSchema(**tg_data)
            self.user = await sync_to_async(user_repository.get_by_params)(id = tg_data.id)
            if not self.user:
                raise Exception
        except Exception:
            await self.close(code=4401)  # Unauthorized
            return
        
        self.group_name = f"player_{self.user.id}"
        
        await self.channel_layer.group_add(self.group_name, self.channel_name)

        await self.accept()
        
    async def disconnect(self, close_code):
        # Убираем из группы и чистим подписку
        await self.channel_layer.group_discard(self.group_name, self.channel_name)
        
    async def receive_json(self, content:Dict=None, bytes_data=None):
        if not content:
            return

        eventname = content.get("eventname")

        if eventname == "tap":
            clicks = content.get("clicks")
            phrase = content.get("phrase")
            try:
                energy, coins, exp = await GameRepository.tap_handler(self.user, clicks, phrase)
                # Ответ только текущему игроку:
                await self.send_json({"eventname": "tap", "energy": energy, "coins": coins, "exp": exp})
            except Exception:
                traceback.print_exc()
            


    async def player_message(self, event):

        payload = event.get("payload", {})
        await self.send_json(payload)