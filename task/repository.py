from typing import List, Optional
from djangotutorial.mysite.redisutils import redis_utils
from user.models import User
from task.models import Task, UserTask
from mysite.repository import Repository


class TaskRepository(Repository):
    
    def __init__(self) -> None:
        self.model = Task
        self.user_model = UserTask
        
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

    def create_user_model_object(self, user_id:int, task_id:int):
        user_task = UserTask.objects.create(
            user_id = user_id,
            task_id = task_id
        )
        user_task.save()
        return user_task
    
    def complete_task(self, user: User, task: Task):
        user_task = self.create_user_model_object(user.id, task.id)
        coins = redis_utils.increment_coins(user.id, task.reward)
        if user.user_squad:
            redis_utils.increment_squad_coins(user.user_squad.squad_id, coins)
        return coins
    
task_repository = TaskRepository()