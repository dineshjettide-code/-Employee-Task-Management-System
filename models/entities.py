from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
import hashlib, secrets

VIEW, EDIT, ADMIN = 1, 2, 4
PRIORITIES = ('Low', 'Medium', 'High')
STATUSES = ('Pending', 'In Progress', 'Completed')

class Person(ABC):
    company = 'Software Company'
    def __init__(self, name):
        self.name = name
    @abstractmethod
    def menu(self): pass

class User(Person):
    def __init__(self, name, username, password_hash):
        super().__init__(name)
        self.username = username
        self.__password_hash = password_hash
    @staticmethod
    def hash_password(password):
        salt = secrets.token_hex(16)
        return salt + ':' + hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 200000).hex()
    def verify(self, password):
        salt, digest = self.__password_hash.split(':')
        return secrets.compare_digest(digest, hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 200000).hex())
    def menu(self): return 'User'

class Admin(User):
    permissions = VIEW | EDIT | ADMIN
    def menu(self): return 'Admin'

class Employee(User):
    permissions = VIEW | EDIT
    def menu(self): return 'Employee'
    @classmethod
    def from_record(cls, record):
        return cls(record['name'], record['id'], record['password_hash'])

@dataclass
class Task:
    id: str
    title: str
    priority: str
    deadline: str
    employee_id: str = ''
    status: str = 'Pending'
    def record(self): return asdict(self)
