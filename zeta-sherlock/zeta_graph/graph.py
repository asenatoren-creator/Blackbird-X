from dataclasses import dataclass, field
from datetime import datetime, timezone
import uuid

def now(): return datetime.now(timezone.utc).isoformat()
@dataclass
class Node:
    id: str; kind: str; value: str; details: dict=field(default_factory=dict); is_root: bool=False; created_at: str=field(default_factory=now)
    def to_dict(self): return {'id':self.id,'kind':self.kind,'value':self.value,'details':self.details,'is_root':self.is_root,'created_at':self.created_at}
@dataclass
class Edge:
    source: str; target: str; relation: str='related'
    def to_dict(self): return {'source':self.source,'target':self.target,'relation':self.relation}
class Graph:
    def __init__(self,max_nodes=500,max_edges=1000): self.nodes={}; self.edges=[]; self.max_nodes=max_nodes; self.max_edges=max_edges
    def add_node(self,kind,value,details=None,is_root=False):
        key=(kind,str(value).strip().lower())
        for n in self.nodes.values():
            if (n.kind,n.value.strip().lower())==key: return n
        if len(self.nodes)>=self.max_nodes: return None
        n=Node(uuid.uuid4().hex,kind,str(value),details or {},is_root); self.nodes[n.id]=n; return n
    def add_edge(self,a,b,relation='related'):
        if a and b and len(self.edges)<self.max_edges and not any(e.source==a and e.target==b and e.relation==relation for e in self.edges): self.edges.append(Edge(a,b,relation))
    def to_dict(self): return {'nodes':[n.to_dict() for n in self.nodes.values()],'edges':[e.to_dict() for e in self.edges]}
