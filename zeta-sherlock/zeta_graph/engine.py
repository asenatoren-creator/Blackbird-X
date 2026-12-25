import json, os
from datetime import datetime
from .graph import Graph

def _base_dir():
    try:
        from android.storage import app_storage_path
        return app_storage_path()
    except Exception:
        return os.path.expanduser('~')

class Investigation:
    def __init__(self):
        self.graph=Graph(); self.last_status='Готово'
    def run_query(self, query):
        node=self.graph.add_node('query', query, {'source':'user input'}, is_root=True)
        return node
    def export_folder(self):
        base=os.path.join(_base_dir(), 'ZETA_GRAPH_OSINT', 'exports')
        os.makedirs(base, exist_ok=True)
        stamp=datetime.now().strftime('%Y%m%d_%H%M%S')
        path=os.path.join(base, f'zeta_graph_{stamp}.json')
        with open(path,'w',encoding='utf-8') as f: json.dump(self.graph.to_dict(),f,ensure_ascii=False,indent=2)
        return path
