
from typing import Dict, List, Optional
from user.models import User
from mysite.redisutils import redis_utils
from mysite.repository import Repository
from .models import Squad, UserSquad
from bot import get_chat_info, download_squad_icon

class SquadRepository(Repository):
    def __init__(self) -> None:
        self.model = Squad
        self.user_model = UserSquad
        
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

    def create_squad(self, link: str, founder: User):
        photo_url, title, chat_id = get_chat_info(link)
        photo_url = download_squad_icon(photo_url, chat_id)
        squad = Squad.objects.create(
            id=chat_id,
            founder_id=founder.id,
            link_to_squad=link,
            title=title,
            photo_url="/"+photo_url
        )
        squad.save()
        redis_utils.incr_squad_coins(squad.id, coins=0)
        self.create_user_model_object(founder.id, squad.id)
        return squad

    def create_user_model_object(self, user_id:int, squad_id:int):
        user_squad = UserSquad.objects.create(
            user_id = user_id,
            squad_id = squad_id
        )
        user_squad.save()
        redis_utils.set_in_squad(user_id, squad_id)
        return user_squad
    

    def get_sorted_squads_by_coins(self):
        sorted_squads_by_coins: Dict[int, int] = redis_utils.get_sorted_squads_by_coins()
        squad_ids = sorted_squads_by_coins.keys()
        return sorted_squads_by_coins, squad_ids
    
    
squad_repository = SquadRepository()