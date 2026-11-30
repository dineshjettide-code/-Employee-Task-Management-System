import re
from datetime import date
from functools import wraps
from models.entities import ADMIN

def required(value):
    value = value.strip()
    if not value: raise ValueError('Value cannot be empty')
    return value

def email(value):
    value = value.strip().lower()
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', value): raise ValueError('Invalid email')
    return value

def deadline(value):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value): raise ValueError('Use YYYY-MM-DD')
    return date.fromisoformat(value).isoformat()

def password(value):
    if len(value) < 8: raise ValueError('Password must have at least 8 characters')
    return value

def admin_only(fn):
    @wraps(fn)
    def wrapper(self, actor, *args, **kwargs):
        if actor is None or not actor.permissions & ADMIN: raise PermissionError('Admin access required')
        return fn(self, actor, *args, **kwargs)
    return wrapper
