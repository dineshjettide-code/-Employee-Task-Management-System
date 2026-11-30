import json, logging
from getpass import getpass
from utils.storage import Store, ROOT
from services.system import System
from models.entities import PRIORITIES, STATUSES, Employee

def ask(label): return input(label + ': ').strip()
def eid(): return ask('Employee ID').upper()
def tid(): return ask('Task ID').upper()
def show(records):
    if not records: print('No records found'); return
    iterator = iter(records)
    for record in iterator:
        print(' | '.join(f'{k}: {v}' for k,v in record.items() if k != 'password_hash'))
def select(options):
    print(' / '.join(options)); return ask('Enter value')
def employee_menu(s, actor):
    while True:
        print('\n1. View My Profile\n2. View Assigned Tasks\n3. Update Task Status\n4. View Completed Tasks\n5. Logout')
        try:
            c=ask('Choice')
            if c=='1': show([s.employee(actor.username)])
            elif c=='2': show(s.tasks(actor.username))
            elif c=='3': s.update_status(actor,tid(),select(STATUSES)); print('Updated')
            elif c=='4': show([t for t in s.tasks(actor.username) if t['status']=='Completed'])
            elif c=='5': return
            else: print('Invalid choice')
        except (ValueError, OSError, PermissionError) as exc: print('Error:',exc)
def manage(s,a):
    while True:
        print('\n1. View all\n2. Search\n3. Update\n4. Delete\n5. Back')
        c=ask('Choice')
        if c=='1': show(s.search())
        elif c=='2': show(s.search(ask('ID or name')))
        elif c=='3':
            i=eid(); field=ask('Field (name/email/department)'); s.update_employee(a,i,**{field:ask('New value')}); print('Updated')
        elif c=='4':
            i=eid()
            if ask('Type YES to confirm')=='YES': s.delete_employee(a,i); print('Deleted')
        elif c=='5': return
        else: print('Invalid choice')
def admin_menu(s,a):
    while True:
        print('\n1. Register Employee\n2. View/Manage Employees\n3. Create Task\n4. Assign Task\n5. View All Tasks\n6. Update Task\n7. Generate Reports\n8. Logout')
        try:
            c=ask('Choice')
            if c=='1': print('Created:',s.register(a,ask('Name'),ask('Email'),ask('Department'),getpass('Employee password: ')))
            elif c=='2': manage(s,a)
            elif c=='3': print('Created:',s.create_task(a,ask('Title'),ask('Deadline YYYY-MM-DD'),select(PRIORITIES)))
            elif c=='4':
                queue=s.waiting(); print('Waiting tasks:',list(queue)); choice=ask('Task ID or NEXT').upper()
                if choice=='NEXT':
                    if not queue: raise ValueError('No waiting tasks')
                    choice=queue.popleft()
                s.assign(a,choice,eid()); print('Assigned')
            elif c=='5': show(s.tasks(ask('Employee ID (blank for all)').upper() or None))
            elif c=='6': s.update_status(a,tid(),select(STATUSES)); print('Updated; latest change:',s.latest_change())
            elif c=='7':
                ids=ask('Employee IDs separated by spaces (blank for all)').upper().split(); records=s.reports(*ids); show(records)
                with (ROOT/'reports/employee_reports.txt').open('a',encoding='utf-8') as f:
                    from datetime import datetime
                    f.write(f'\nReport {datetime.now().isoformat()}\n'+json.dumps(records,indent=2)+'\n')
                print('Report saved')
            elif c=='8': return
            else: print('Invalid choice')
        except (ValueError,OSError,PermissionError) as exc: print('Error:',exc); logging.warning('Operation failed: %s',exc)
def main():
    try:
        s=System(Store(ROOT/'data/records.json'))
        while s.db['admin'] is None:
            print('First run: create password for username admin')
            try: s.setup(getpass('New admin password (8+ characters): '))
            except ValueError as exc: print(exc)
        while True:
            print('\nEMPLOYEE TASK MANAGEMENT SYSTEM\n1. Admin Login\n2. Employee Login\n3. Exit')
            c=ask('Choice')
            if c=='3': print('Goodbye'); return
            if c not in ('1','2'): print('Invalid choice'); continue
            try:
                actor=s.login(ask('Username / Employee ID'),getpass('Password: '),admin=c=='1')
                print('Welcome',actor.name)
                if actor.menu()=='Admin': admin_menu(s,actor)
                else: employee_menu(s,actor)
            except (ValueError,OSError,PermissionError) as exc: print('Error:',exc)
    except (OSError,ValueError,KeyError) as exc: print('Startup/storage error:',exc); logging.exception('Application error')
    except (KeyboardInterrupt,EOFError): print('\nExiting')
if __name__=='__main__': main()
