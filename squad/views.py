from typing import Dict
from django.http.response import JsonResponse
from rest_framework.decorators import action
from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from django.db import transaction
from .repository import squad_repository
from .serializers import SquadSerializer
from mysite.redisutils import redis_utils
from user.models import User
from mysite.utils import with_query_params, with_user
# Create your views here.

class SquadViewSet(viewsets.ViewSet):
    
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=["get"], url_path="my-squad", url_name="my-squad")
    @with_user(prefetch=['user_squad'])
    def my_squad(self, request: Request, user: User):
        user_squad = user.user_squad.first()
        return JsonResponse(user_squad.squad_id)
    
    @action(detail=False, methods=["get"], url_path="squads", url_name="squads")
    @with_user()
    def get_squads(self, request: Request, user: User):
        sorted_squads_by_coins, squad_ids = squad_repository.get_sorted_squads_by_coins()
        squads = squad_repository.get_by_params(return_list=True, id__in=squad_ids)
        resp = [SquadSerializer(squad, coins=sorted_squads_by_coins[squad.id]).data for squad in squads]
        return JsonResponse(resp)
    
    
    @action(detail=False, methods=["post"], url_path="join-squad", url_name="join-squad")
    @with_query_params()
    @with_user(prefetch=['user_squad'])
    def join_squad(self, request: Request, user: User, squad_id:int):
        with transaction.atomic():
            squad = squad_repository.get_by_params(id = squad_id)
            if not squad:
                return Response(exception=True, status=404)
            
            if user.user_squad:
                squad_repository.delete(user.user_squad.squad_id, is_user_model=True)
            
            user_squad_row = squad_repository.create_user_model_object(user.id, user.user_squad.squad_id)
            return JsonResponse(user_squad_row)
    
    @action(detail=False, methods=["post"], url_path="create-squad", url_name="create-squad")
    @with_query_params()
    @with_user(prefetch=['user_squad'])
    def create_squad(self, request: Request, user: User, squad_link:str):
        with transaction.atomic():
            squad_with_same_link = squad_repository.get_by_params(link = squad_link)
            if squad_with_same_link:
                return Response(exception=True, status=400)
            squad_repository.delete(user.id, is_user_model=True)
            squad = squad_repository.create_squad(squad_link)
            return SquadSerializer(squad).data