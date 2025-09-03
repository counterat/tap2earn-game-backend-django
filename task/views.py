from django.http import JsonResponse
from django.shortcuts import render
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from bot import check_is_user_in_chat
from djangotutorial.mysite.redisutils import redis_utils
from .repository import task_repository
from .serializer import TaskSerializer

from .models import Task
from user.models import User
from mysite.utils import with_query_params, with_user

# Create your views here.


class TaskViewSet(ViewSet):
    
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=["get"], url_path="tasks", url_name="tasks")
    @with_user(prefetch=['user_tasks'])
    def get_tasks(self, request: Request, user: User):
        tasks_completed_by_user = user.user_tasks.all()
        completed_tasks_ids = [t.task_id for t in tasks_completed_by_user]
        all_tasks = task_repository.get_by_params(return_list=True)
        resp = []
        for task in all_tasks:
            resp.append(
                TaskSerializer(task, is_completed=task.id in completed_tasks_ids).data
            )
        return JsonResponse(resp)
    
    @action(detail=False, methods=["post"], url_path="check-task", url_name="check-task")
    @with_query_params()
    @with_user(prefetch=['user_tasks', "user_squad"])
    def check_task(self, request: Request, user: User, task_id: int):
        tasks_completed_by_user = user.user_tasks.all()
        completed_tasks_ids = [t.task_id for t in tasks_completed_by_user]
        task: Task = task_repository.get_by_params(id = task_id)
        if task.is_permanent:
            return Response(exception=True, status=400)
        elif task.id in completed_tasks_ids:
            return Response(exception=True, status=400)
        is_completed = False
        if "t.me" in task.link:
            is_user_in_chat = check_is_user_in_chat(task.link, user_id=user.id)
            if is_user_in_chat:
                coins = task_repository.complete_task(user, task)
            is_completed = True
        else:
            coins = task_repository.complete_task(user, task)
            is_completed = True
        return is_completed