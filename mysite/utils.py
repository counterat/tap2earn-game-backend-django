from functools import wraps
import hashlib
import hmac
import re
from typing import get_type_hints
from urllib.parse import unquote
import json

from rest_framework.request import Request
from rest_framework.response import Response

from user.schemas import TelegramUserSchema
from user.repository import user_repository
from mysite.settings import BOT_TOKEN, test_user

ENV = "DEV"

def with_headers(*header_names):
    def decorator(func):
        @wraps(func)
        def wrapper(self, request, *args, **kwargs):
            for name in header_names:
                value = request.headers.get(name)
                kwargs[name.lower()] = value
            return func(self, request, *args, **kwargs)
        return wrapper
    return decorator

def validate_init_data(init_data: str, bot_token: str):
    try:
        print(init_data)
        if  ENV == 'DEV':
            return True, test_user(init_data)
                
            
        vals = {k: unquote(v) for k, v in [s.split('=', 1) for s in init_data.split('&')]}
        data_check_string = '\n'.join(f"{k}={v}" for k, v in sorted(vals.items()) if k != 'hash')

        secret_key = hmac.new("WebAppData".encode(), bot_token.encode(), hashlib.sha256).digest()
        h = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256)
        print(vals)
        return h.hexdigest() == vals['hash'], json.loads(vals['user'])
    except:
        return None, None
        
def with_user(joins=[], prefetch=[]):
    def decorator(func):
        @wraps(func)
        def wrapper(self, request: Request, *args, **kwargs):
            initdata = request.headers.get("Authorization")
            is_valid_initdata, tg_data = validate_init_data(initdata, BOT_TOKEN)
            if not initdata or not is_valid_initdata:
                return Response(exception=True, status=401)
            tg_data = TelegramUserSchema(**tg_data)
            user = user_repository.get_by_params(joins, prefetch, id = tg_data.id)
            if not user:
                return Response(exception=True, status=401)
            kwargs['user'] = user     
            return func(self, request, *args, **kwargs)
        return wrapper
    return decorator


def with_query_params():
    def decorator(func):
        def wrapper(self, request: Request, *args, **kwargs):
            hints = get_type_hints(func)
            params = request.query_params.dict()
            for param, type_of_param in hints.items():
                if param in ['request', "self", "user"]:
                    continue
                try:
                    value_of_param = params.get(param)
                    if type_of_param(value_of_param):
                        kwargs[param] = type_of_param(value_of_param)
                except:
                    return Response(exception=True, status=400)
            return func(self, request, *args, **kwargs)
        return wrapper
    return decorator

    