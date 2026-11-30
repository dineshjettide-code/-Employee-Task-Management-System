from collections import deque
from datetime import date
import logging
from models.entities import User, Admin, Employee, Task, PRIORITIES, STATUSES
from utils.validation import required, email, deadline, password, admin_only

class System:
    def __init__(self, store):
        self.store = store
        self.db = store.load()
    def commit(self):
        try: self.store.save(self.db)
        except Exception:
            self.db = self.store.load()
            raise
    def setup(self, secret):
        if self.db['admin'] is not None: raise ValueError('Admin already exists')
        self.db['admin'] = User.hash_password(password(secret)); self.commit()
    def login(self, username, secret, admin=False):
        if admin:
            user = Admin('Administrator', 'admin', self.db['admin']) if username == 'admin' and self.db['admin'] else None
        else:
            record = self.db['employees'].get(username.upper())
            user = Employee.from_record(record) if record else None
        if user is None or not user.verify(secret): raise ValueError('Invalid credentials')
        logging.info('Login: %s', user.username)
        return user
    def employee(self, eid):
        if eid not in self.db['employees']: raise ValueError('Invalid employee ID')
        return self.db['employees'][eid]
    def task(self, tid):
        if tid not in self.db['tasks']: raise ValueError('Invalid task ID')
        return self.db['tasks'][tid]
    @admin_only
    def register(self, actor, name, mail, department, secret):
        name, mail, department = required(name), email(mail), required(department)
        if mail in {e['email'] for e in self.db['employees'].values()}: raise ValueError('Email already exists')
        hashed = User.hash_password(password(secret))
        self.db['employee_seq'] += 1
        eid = f"EMP{self.db['employee_seq']:03d}"
        self.db['employees'][eid] = dict(id=eid, name=name, email=mail, department=department, password_hash=hashed)
        self.commit(); return eid
    def search(self, query=''):
        return sorted([e for e in self.db['employees'].values() if query.lower() in e['name'].lower() or query.upper() in e['id']], key=lambda e:e['name'].lower())
    @admin_only
    def update_employee(self, actor, eid, **changes):
        e = self.employee(eid); updated = e.copy()
        for key, value in changes.items():
            if key not in ('name','email','department'): raise ValueError('Invalid field')
            updated[key] = email(value) if key == 'email' else required(value)
        if any(x['email']==updated['email'] and x['id']!=eid for x in self.db['employees'].values()): raise ValueError('Duplicate email')
        self.db['employees'][eid] = updated; self.commit()
    @admin_only
    def delete_employee(self, actor, eid):
        self.employee(eid)
        if any(t['employee_id']==eid for t in self.db['tasks'].values()): raise ValueError('Cannot delete employee with assigned tasks; reassign first')
        del self.db['employees'][eid]; self.commit()
    @admin_only
    def create_task(self, actor, title, due, priority='Medium'):
        title, due = required(title), deadline(due)
        if priority not in PRIORITIES: raise ValueError('Invalid priority')
        self.db['task_seq'] += 1; tid = f"TASK{self.db['task_seq']:03d}"
        self.db['tasks'][tid] = Task(tid,title,priority,due).record(); self.commit(); return tid
    def waiting(self):
        return deque(t['id'] for t in self.db['tasks'].values() if not t['employee_id'])
    @admin_only
    def assign(self, actor, tid, eid):
        self.employee(eid); t = self.task(tid)
        t['employee_id'] = eid; self.commit()
    def update_status(self, actor, tid, status):
        t = self.task(tid)
        if actor is None or (actor.menu() != 'Admin' and t['employee_id'] != actor.username): raise PermissionError('Not your task')
        if status not in STATUSES: raise ValueError('Invalid status')
        if not t['employee_id']: raise ValueError('Assign task first')
        self.db['history'].append({'task':tid,'old':t['status'],'new':status})
        t['status'] = status; self.commit()
    def latest_change(self):
        stack = self.db['history'].copy()
        return stack.pop() if stack else None
    def tasks(self, eid=None):
        return [t for t in self.db['tasks'].values() if eid is None or t['employee_id']==eid]
    def overdue(self, tasks):
        for t in tasks:
            if t['status']!='Completed' and date.fromisoformat(t['deadline']) < date.today(): yield t
    def report(self, eid):
        e = self.employee(eid); tasks = self.tasks(eid); total = len(tasks)
        counts = {s:sum(t['status']==s for t in tasks) for s in STATUSES}
        return dict(employee=e['name'], id=eid, total=total, completed=counts['Completed'], pending=counts['Pending'], in_progress=counts['In Progress'], overdue=len(list(self.overdue(tasks))), completion=round(counts['Completed']/total*100,2) if total else 0)
    def reports(self, *ids):
        ids = ids or tuple(self.db['employees'])
        # Divide and conquer recursion keeps recursion depth logarithmic.
        def collect(items):
            if not items: return []
            if len(items)==1: return [self.report(items[0])]
            mid=len(items)//2
            return collect(items[:mid])+collect(items[mid:])
        return collect(ids)
