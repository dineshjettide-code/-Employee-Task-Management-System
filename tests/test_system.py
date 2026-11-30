import unittest, tempfile
from pathlib import Path
from services.system import System
from utils.storage import Store
from models.entities import Employee, User, Person
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.store=Store(Path(self.tmp.name)/'records.json'); self.s=System(self.store)
        self.s.setup('admin1234'); self.a=self.s.login('admin','admin1234',True)
        self.e=self.s.register(self.a,'Alice','alice@example.com','IT','employee123')
    def test_crud(self):
        self.s.update_employee(self.a,self.e,name='Bob'); self.assertEqual(self.s.search('Bob')[0]['id'],self.e)
        self.s.delete_employee(self.a,self.e); self.assertEqual(self.s.search(),[])
        self.assertNotEqual(self.s.register(self.a,'New','new@example.com','IT','employee123'),self.e)
    def test_workflow(self):
        t=self.s.create_task(self.a,'Build','2000-01-01'); self.assertEqual(self.s.waiting().popleft(),t)
        self.s.assign(self.a,t,self.e); self.assertEqual(self.s.report(self.e)['overdue'],1)
        actor=self.s.login(self.e,'employee123'); self.s.update_status(actor,t,'Completed')
        self.assertEqual(self.s.report(self.e)['completion'],100); self.assertEqual(self.s.latest_change()['new'],'Completed')
        self.assertEqual(System(self.store).task(t)['status'],'Completed')
        self.assertEqual(len(self.s.reports(self.e)),1)
        with self.assertRaises(ValueError): self.s.delete_employee(self.a,self.e)
    def test_validation(self):
        with self.assertRaises(ValueError): self.s.login(self.e,'wrong')
        with self.assertRaises(ValueError): self.s.register(self.a,'X','bad','IT','employee123')
        with self.assertRaises(ValueError): self.s.create_task(self.a,'X','2026-02-30')
        with self.assertRaises(ValueError): self.s.employee('bad')
    def test_permissions(self):
        actor=self.s.login(self.e,'employee123'); t=self.s.create_task(self.a,'X','2030-01-01')
        with self.assertRaises(PermissionError): self.s.create_task(actor,'X','2030-01-01')
        with self.assertRaises(PermissionError): self.s.update_status(actor,t,'Completed')
    def test_mro(self): self.assertEqual(Employee.mro()[:3],[Employee,User,Person])
    def test_zero(self): self.assertEqual(self.s.report(self.e)['completion'],0)
if __name__=='__main__': unittest.main()
