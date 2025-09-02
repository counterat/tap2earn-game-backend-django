from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from django.http import JsonResponse
from mysite.redisutils import redis_utils
from .models import User
from .repository import user_repository
from django.conf import settings
from .schemas import TelegramUserSchema
from mysite.utils import validate_init_data, with_headers, with_user
from rest_framework.permissions import AllowAny
from mysite.settings import BOT_TOKEN
from .serializers import PublicUserSerializer, UserSerializer
from django.db import transaction
from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action

# Create your views here.

class UserViewSet(ViewSet):
    permission_classes = [AllowAny]
    
    
    @action(detail=False, methods=["post"], url_path="create", url_name="create")
    @with_headers('Authorization')
    def create_user(self, request:Request, authorization:str=None):
        print(authorization, "authorization")
        is_valid_initdata, tg_data = validate_init_data(authorization, BOT_TOKEN)
        if not authorization or not is_valid_initdata:
            return Response(exception=True, status=401)
        tg_data = TelegramUserSchema(**tg_data)
            
        user = user_repository.get_by_params(id = tg_data.id)
        if not user:
            with transaction.atomic():
                user, balances = user_repository.create(tg_data)
        else:
            return Response(exception=True, status=409)
        serializer = UserSerializer(user, context={"request": request})
        return JsonResponse({
            "user":serializer.data,
            "balances":balances
        }, status=201)

    @action(detail=False, methods=["get"], url_path="me", url_name="me")
    @with_user()
    def get_user(self, request: Request, user: User):
        balances = user_repository.get_or_create_balances(user.id, is_create=False)
        serializer = UserSerializer(user, context={"request": request})
        return JsonResponse({
            "user":serializer.data,
            "balances":balances
        }, status=200)
        
    @action(detail=False, methods=['get'], url_path='tapped-by-tapbot')
    @with_user()
    def get_tapped_by_tapbot(self, request: Request, user: User):
        coins_tapped = redis_utils.get_tapped_by_tapbot(user.id)
        return Response(coins_tapped)
    
    @action(detail=False, methods=['post'], url_path='claim-tapped-by-tapbot')
    @with_user()
    def claim_tapped_by_tapbot(self, request: Request, user: User):
        coins_tapped = redis_utils.get_tapped_by_tapbot(user.id)
        if coins_tapped:
            coins = redis_utils.increment_coins(user.id, coins_tapped)
            experience = redis_utils.increment_experience(user.id, coins_tapped)
            return JsonResponse(
                {
                    "coins":coins,
                    "experience":experience
                }
            )
        
    @action(detail=False, methods=['post'], url_path='refill-energy')
    @with_user()
    def refill_energy(self, request: Request, user: User):
        refills_made = redis_utils.change_refills_made(user.id)
        if refills_made:
            max_energy = redis_utils.get_maxenergy(user_id=user.id)
            energy = redis_utils.increment_energy(user.id, max_energy, is_set=True)
            return JsonResponse(
                {
                    "max_energy":max_energy,
                    "energy":energy
                }
            )
        return Response(exception=True, status=400)
    
    @action(detail=False, methods=['get'], url_path='friends')
    @with_user(prefetch=['invited_users'])
    def friends(self, request: Request, user: User):
        invited_users = user.invited_users.all()
        invited_users_and_income_from_them = {}
        for invited_user in invited_users:
            coins_clicked_for_friend = redis_utils.increment_clicked_for_friend(invited_user.id, 0)
            invited_users_and_income_from_them[invited_user.id] = coins_clicked_for_friend
        data = PublicUserSerializer(invited_users, many=True, context={"request": request}).data
        data = [{**pub_user_data, "income": invited_users_and_income_from_them[pub_user_data['id']]} for pub_user_data in data]
        return Response(data)
    
    @action(detail=False, methods=['get'], url_path='leaderboard')
    @with_user()
    def leaderboard(self, request: Request, user: User):
        leaderboard = redis_utils.get_users_leaderboard()
        leaderboard_resps = []
        all_users_ids_in_leaderboard = [int(leaderboard_pair[0]) for leaderboard_pair in leaderboard]
        all_users = user_repository.get_by_params(return_list=True, id__in=all_users_ids_in_leaderboard)
        all_users = {user.id:user for user in all_users}
        for leaderboard_pair in leaderboard:
            user_id = int(leaderboard_pair[0])
            user = all_users[user_id]
            income = int(leaderboard_pair[1])
            leaderboard_resps.append(
                PublicUserSerializer(user, income=income, context={"request": request}).data
            )
        return Response(leaderboard_resps)