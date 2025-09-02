from django.db import models
from typing import List, Optional

class Repository:
    def __init__(self, model:models.Model) -> None:
        self.model = model
    
    def get_by_params(self, joins:Optional[List[str]]=None, prefetch:Optional[List[str]]=None, return_list=False, **kwargs):
        qs = self.model.objects
        
        if joins:
            qs = qs.select_related(*joins)  # только для FK / OneToOne

        if prefetch:
            qs = qs.prefetch_related(*prefetch)
        
        response = qs.filter(**kwargs)
        if return_list:
            return response.all()
        return response.first()