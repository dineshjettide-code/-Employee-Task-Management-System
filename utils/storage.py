import json, logging, os, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for folder in ('data','logs','reports'):
    (ROOT / folder).mkdir(exist_ok=True)
logging.basicConfig(filename=ROOT/'logs/application.log', level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

class Store:
    def __init__(self, path):
        self.path = Path(path)
    def load(self):
        try:
            with self.path.open(encoding='utf-8') as f: return json.load(f)
        except FileNotFoundError:
            return {'employees': {}, 'tasks': {}, 'employee_seq': 0, 'task_seq': 0, 'admin': None, 'history': []}
    def save(self, data):
        temp = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', dir=self.path.parent, delete=False, encoding='utf-8') as f:
                temp = f.name
                json.dump(data, f, indent=2)
            os.replace(temp, self.path)
        except (OSError, TypeError):
            logging.exception('Save failed')
            raise
        else:
            logging.info('Records saved')
        finally:
            if temp and os.path.exists(temp): os.unlink(temp)
