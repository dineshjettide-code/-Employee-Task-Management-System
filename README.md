# Employee Task Management System
## Project documentation
**Level:** Medium | **Technology:** Core Python 3.10+ | **Interface:** CLI

### Abstract and objectives
The application manages employee records, assigns work, tracks deadlines and produces employee-wise performance reports. Administrators manage records and employees can view their own profile and update their assigned tasks. The system uses only Python standard-library modules and persistent JSON storage.

### Installation and execution
1. Extract the ZIP and open the extracted project folder in VS Code.
2. Open a terminal in the folder containing main.py.
3. Run `python main.py` (or `py main.py` on Windows).
4. On first launch, create an administrator password of at least eight characters. The administrator username is `admin`. Password entry is hidden in a normal terminal.
5. Register an employee with a name, email, department and password. Note the generated employee ID. Employee login uses that ID and password.
6. No pip installation is required. Run `python -m unittest discover -v` to test.

### Architecture and modules
`main.py` handles menus and input; `models/entities.py` defines Person, User, Admin, Employee and Task; `services/system.py` implements business rules; `utils/validation.py` validates input and defines the access decorator; `utils/storage.py` handles persistent storage and logging. `tests/test_system.py` tests core workflows.

Flow: CLI -> System service -> models/validation -> Store -> JSON file. The System contains a Store object (composition). The inheritance tree is Person -> User -> Admin and Employee. Person is abstract. The role-specific menu method demonstrates polymorphism.

### Functional requirements and usage
- Main menu: Admin Login, Employee Login, Exit.
- Admin menu: Register Employee, View/Manage Employees, Create Task, Assign Task, View All Tasks, Update Task, Generate Reports, Logout.
- Employee management submenu: view, search by ID/name, update name/email/department, delete. Deletion is blocked while tasks reference the employee; reassign them first to preserve integrity.
- Create a task with title, priority (Low/Medium/High), and deadline (YYYY-MM-DD). Assign by ID or select NEXT to assign the oldest waiting task. View all tasks or filter by employee ID. Update Task changes status.
- Employee menu: View My Profile, View Assigned Tasks, Update Task Status, View Completed Tasks, Logout. Employees cannot change another employee's task.
- Reports show total, completed, pending, in-progress, overdue and completion percentage. Enter one or more employee IDs or leave blank for all employees. Reports are appended to reports/employee_reports.txt.
- Overdue means deadline earlier than today's date and status not Completed. Pending counts only the Pending status; in-progress is counted separately. Completion = completed / total * 100, or zero if no tasks.

### Data design
`data/records.json` is created on first successful setup. Its root contains employees and tasks (nested dictionaries keyed by unique IDs), monotonic employee_seq and task_seq counters, admin password hash, and status history. Employee fields: id, name, email, department, password_hash. Task fields: id, title, priority, deadline, employee_id, status. Empty employee_id denotes an unassigned task. Passwords use salted PBKDF2-HMAC-SHA256 hashes. Writes replace the JSON file atomically; logs and reports append to text files. Records survive restart.

### Mandatory Python concepts mapping
| Concept | Implementation |
|---|---|
| List, tuple, set | tasks(), STATUSES/PRIORITIES, unique email validation |
| Dictionary, nested dictionary | employee/task records and db |
| Stack, queue | latest_change() uses pop; waiting() returns deque, NEXT uses popleft |
| Arithmetic, comparison, logical, assignment | report calculations, deadlines, login checks, counters |
| Membership, identity, bitwise | ID checks, is None, permission flags and access decorator |
| User-defined functions, positional/keyword/default arguments | create_task and other service functions |
| *args, **kwargs | reports(*ids), update_employee(**changes), decorator |
| Lambda, recursion | search sorting, recursive report collection |
| Classes, objects, constructors | Person, User, System, Store, Task (dataclass constructor) |
| Instance/class variables | name, username, company, permissions |
| Instance/class/static methods | verify, Employee.from_record, User.hash_password |
| Encapsulation | User.__password_hash |
| Inheritance, multilevel, hierarchical | Person -> User -> Employee/Admin |
| Polymorphism, overriding, abstraction, super | menu methods, ABC, parent constructors |
| MRO | Employee.mro() verified by test_mro |
| Composition | System contains Store |
| File create/read/write/append | Store.load/save, report append and logging |
| try/except/else/finally, multiple exceptions, raise | Store.save, CLI handlers, validation |
| Decorators | admin_only, classmethod, staticmethod |
| Generators, iterators | overdue() yields tasks; show() uses iter |
| Regex, logging | email/deadline validation and application.log |

### Example demonstration (illustrative)
Register Alice, alice@example.com, IT, password of your choice. First employee ID is EMP001. Create a High priority task called Build API with a future deadline. Assign TASK001 to EMP001. Log out, log in as EMP001 and change TASK001 to In Progress and then Completed. Log back in as admin and generate the EMP001 report. Expected total 1, completed 1, pending 0, in-progress 0, overdue 0, completion 100%. Restart and verify the task remains completed.

### Testing
Six automated tests cover CRUD and ID uniqueness, task workflow and persistence, input validation, access restrictions, MRO, and zero-task reporting. See TEST_RESULTS.txt for actual test execution output. Interactive terminal behavior is not exhaustively tested.

### Limitations and future enhancements
This is a single-process educational CLI, not a multi-user production server. No database, GUI, password recovery, audit tamper protection or concurrent file locking is included. Users with direct access to local files can modify records; protect the project directory with OS permissions. Admin task update means status update; reassignment is available separately. Recursion and MRO are included for learning. The employee submenu extends the requested menu to expose all CRUD requirements.

### Conclusion
The project integrates Core Python concepts into a persistent employee/task workflow with role-based menus, validation, reporting and automated tests.

## Optional browser interface and learning guide
Run `python web_server.py` from the project root, then open `http://127.0.0.1:8000` in your browser. First-time setup creates the admin password; existing records and credentials are reused. The Learn the Code tab is available without signing in. The original CLI remains available through `python main.py`. Do not run the CLI and web server simultaneously because both write the same JSON file. This is a local educational server, not a production web deployment. Stop with Ctrl+C.
