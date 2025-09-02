from datetime import datetime
import secrets
import statistics
import time
import traceback
from typing import Dict
import redis
from .settings import REDIS_URL

r = redis.Redis.from_url(REDIS_URL, decode_responses=True)

class RedisUtils:
    
    def __init__(self) -> None:
        pass
    
    def get_all_energy_rows(self):
        keys = r.keys("energy:*")
        result = {}
        for key in keys:
            
            value = r.get(key)
            key = key.replace("energy:", "")
            result[int(key)] = int(value) if value is not None else 0
        return result
    
    def incr_squad_coins(self, squad_id: int, coins: int = 0):
        coins = r.zincrby("squad_coins", coins, squad_id)
        return coins
    
    def get_squad_coins(self, squad_id: int):
        coins = r.zscore("squad_coins", squad_id)
        return int(coins) if coins else 0

    def increment_squad_coins(self, squad_id: int, batch: int):
        squad_coins = r.zincrby("squad_coins", batch, squad_id)
        return int(squad_coins)
    
    def get_all_users_invited_by(self):
        keys = r.keys("invited_by:*")
        result = {}
        for key in keys:
            value = r.get(key)
            result[int(key)] = int(value) if value else 0
        return result
    
    def set_in_squad(self, user_id:int, squad_id:int):
        r.set(f"in_squad:{user_id}", squad_id)
        
    def get_in_squad(self, user_id:int):
        value = r.get(f'in_squad:{user_id}')
        if value:
            return int(value)
        return None
    
    def init_user_state(self, user_id: int, coins: int = 0, experience: int = 0, energy: int = 1000, invited_by: int = None):
        r.setnx(f"coins:{user_id}", coins)
        r.setnx(f"experience:{user_id}", experience)
        r.setnx(f"energy:{user_id}", energy)
        r.setnx(f'coins_per_click:{user_id}', 1)
        r.setnx(f"maxenergy:{user_id}", energy)
        coins_per_click, maxenergy = 1, energy
        tapped_by_tapbot =  r.setnx(f"tapped_by_tapbot:{user_id}", 0)
        if invited_by:
            invited_by =  r.setnx(f"invited_by:{user_id}", invited_by)
        return coins, experience, energy, coins_per_click, maxenergy

    def get_user_state(self, user_id: int):
        coins = r.get(f"coins:{user_id}")
        experience = r.get(f"experience:{user_id}")
        energy = r.get(f"energy:{user_id}")
        coins_per_click = r.get(f"coins_per_click:{user_id}")
        maxenergy = r.get(f"maxenergy:{user_id}")
        return coins, experience, energy, coins_per_click, maxenergy
    
    
    def get_clicked_today(self, user_id: int):
        key = f"clicked_today:{user_id}"
        clicked_today =  r.get(key)
        return clicked_today
    
    def increment_clicked_today(self, user_id: int, batch: int):
        key = f"clicked_today:{user_id}"

        # INCRBY автоматически создаст ключ, если его нет
        is_new = not  r.exists(key)

        clicked_today =  r.incrby(key, batch)

        if is_new:
            r.expire(key, 86400)  # 24 часа в секундах

        return clicked_today
    
    def increment_clicked_for_friend(self, user_id:int, batch: int):
        key = f'clicked_for_friend:{user_id}'
        clicked_for_friend =  r.incrby(key, batch)
        return clicked_for_friend
    
    def get_refills_made(self, user_id:int):
        key = f"refills_made:{user_id}"
        value =  r.get(key)
        if not value:
            return 0
        return int(value)
    
    
    def change_refills_made(self, user_id:int):
        key = f"refills_made:{user_id}"
        value =  r.get(key)
        if not value:
            value =  r.setnx(key, 1)
            r.expire(key, 24*60*60)
        value = int(value)
        if value < 20:
            value =  r.incr(key, 1)
            return value
        
    def increment_tapped_by_tapbot(self, user_id: int, batch: int):
        return  r.incrby(f"tapped_by_tapbot:{user_id}", batch)
    
    def decrement_tapped_by_tapbot(self, user_id: int, batch: int):
        return  r.decrby(f"tapped_by_tapbot:{user_id}", batch)
    
    def get_tapped_by_tapbot(self, user_id: int):
        tapped_by_tapbot = int( r.get(f"tapped_by_tapbot:{user_id}"))
        return tapped_by_tapbot
    
    def increment_experience(self, user_id: int, batch: int):
        return  r.incrby(f"experience:{user_id}", batch)
    
    def increment_coins(self, user_id: int, batch: int) -> int:
        print("batch", batch)
        r.zincrby("coins", int(batch), user_id)
        if batch > 0:
            return  r.incrby(f"coins:{user_id}", batch)
        return  r.decrby(f"coins:{user_id}", abs(int(batch)))
    
    def decrement_energy(self, user_id: int, batch: int) -> int:
        return  r.decrby(f"energy:{user_id}", batch)

    def increment_energy(self, user_id: int, batch: int, is_set:bool=False) -> int:
        if not is_set:  
            return  r.incrby(f"energy:{user_id}", batch)
        return  r.set(f"energy:{user_id}", batch)
    
    def get_maxenergy(self, user_id:int):
        maxenergy =  r.get(f"maxenergy:{user_id}")
        return int(maxenergy)
        
    def decrement_maxenergy(self, user_id: int, batch: int) -> int:
        return  r.decrby(f"maxenergy:{user_id}", batch)

    def increment_maxenergy(self, user_id: int, batch: int) -> int:
        return  r.incrby(f"maxenergy:{user_id}", batch)

    def get_user_coins(self, user_id:int):
        return  int ( r.get(f'coins:{user_id}'))
    
    def increment_coins_per_click(self, user_id: int, batch: int):
        return int(  r.incrby(f"coins_per_click:{user_id}", batch))
    
    def decrement_coins_per_click(self, user_id: int, batch: int):
        return int( r.decrby(f"coins_per_click:{user_id}", batch))
    
    def get_coins_per_click(self, user_id:int):
        coins_per_click = int( r.get(f"coins_per_click:{user_id}"))
        return coins_per_click
    
    def change_state_by_clicks(self, user_id: int, batch: int):
        coins_per_click = int( r.get(f"coins_per_click:{user_id}"))
        coins = coins_per_click * batch
        energy = int( r.get(f'energy:{user_id}'))
        is_rate_limited =  self.is_rate_limited(user_id)
        print(energy, coins, is_rate_limited, "energy, coins, is_rate_limited")
        if energy >= coins and not is_rate_limited:
            energy =  self.decrement_energy(user_id, coins)
            coins_user =  self.increment_coins(user_id, coins)
            exp =  self.increment_experience(user_id, coins)
            self.add_click_timestamp(user_id, coins_per_click)
            in_squad =  self.get_in_squad(user_id)
            if in_squad:
                self.increment_squad_coins(in_squad, coins)
            return energy, coins_user, exp, coins_per_click
        raise Exception
    
    def get_users_leaderboard(self):
        leaderboard =  r.zrevrange("coins", 0, -1, withscores=True)
        return leaderboard
    
    def generate_phrase_for_user(self, user_id: int) -> str:
        timestamp = int(datetime.utcnow().timestamp())
        salt = secrets.token_hex(4)
        phrase = f"{salt}"
        key = f"click_phrase:{user_id}"
        r.set(key, phrase)
        return phrase

    def get_phrase(self, user_id: int):
        resp =  r.get(f"click_phrase:{user_id}")
        return resp

    def is_valid_phrase(self, user_id:int, phrase: str):
        resp =  self.get_phrase(user_id)
        return resp == phrase
        
    def is_rate_limited(self,user_id: int, max_rate: int = 61) -> bool:
        now_sec = int(time.time())
        key = f"click_rate:{user_id}"
        count =  r.incr(key)
        r.expire(key, 60)
        return count > max_rate

    def create_tapbot(self, user_id:int, minutes_to_work:int=6*60):
        key = f"tapbot:{user_id}"
        r.setnx(key, 0)
        r.expire(key, minutes_to_work*60)
        
        
    def get_tapbot(self, user_id:int):
        key = f"tapbot:{user_id}"
        coins_tapped = int( r.get(key))
        return coins_tapped
    
    def increment_tapbot(self, user_id:int, batch:int):
        key = f"tapbot:{user_id}"
        coins_tapped =  r.incrby(key, batch)
        return coins_tapped
    
        
    def get_all_tapbots(self):
        keys =  r.keys("tapbot:*")
        result = {}

        for key in keys:
            value =  r.get(key)
            result[int(key)] = int(value) if value else 0

        return result        
    
    # Получить топ сквадов по коинам (по убыванию)
    def get_sorted_squads_by_coins(self, limit: int = 100) -> Dict[int, int]:
        # ZREVRANGE: от большего к меньшему, WITHSCORES=True — вернуть также количество коинов
        top_squads =  r.zrevrange("squad_coins", 0, limit - 1, withscores=True)
        return {int(squad_id): int(coins) for squad_id, coins in top_squads}

    
    def decrement_coins(self, user_id: int, batch: int) -> int:
        
        coins = int( r.get(f"coins:{user_id}"))
        if coins >= batch:
            r.zincrby("coins", -batch, user_id)
            new_coins =  self.increment_coins(user_id, -batch)    
            return new_coins
        return coins
    
    def add_click_timestamp(self, user_id: int, clicks: int):
        timestamp = datetime.utcnow().timestamp()
        member = f"{timestamp}:{clicks}"
        r.zadd(f"click_history:{user_id}", {member: timestamp})
        r.expire(f"click_history:{user_id}", 60)

    def is_human_clicking(self, user_id: int, window: int = 10) -> bool:
        raw_entries =  r.zrange(f"click_history:{user_id}", -window, -1)
        timestamps = []
        clicks = []

        for entry in raw_entries:
            try:
                ts_str, clicks_str = entry.split(":")
                timestamps.append(float(ts_str))
                clicks.append(int(clicks_str))
            except ValueError:
                traceback.print_exc()
                continue

        if len(timestamps) < 3:
            return True  # недостаточно данных для оценки

        intervals = [t2 - t1 for t1, t2 in zip(timestamps[:-1], timestamps[1:])]
        avg_clicks = sum(clicks) / len(clicks)

        try:
            variance = statistics.variance(intervals)
        except statistics.StatisticsError:
            traceback.print_exc()
            return True  # на всякий случай

        too_uniform = False #variance < 0.005     # почти одинаковые интервалы
        too_clicky = avg_clicks > 25       # много кликов за батч

        if too_uniform:
            print(f"[BOT] suspiciously stable intervals: {intervals} → variance={variance:.5f}")
        if too_clicky:
            print(f"[BOT] avg_clicks too high: {avg_clicks:.2f}")

        return not (too_uniform or too_clicky)

redis_utils = RedisUtils()