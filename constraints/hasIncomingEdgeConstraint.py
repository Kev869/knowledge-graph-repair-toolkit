from constraints.baseConstraint import BaseConstraint

class HasIncomingEdge(BaseConstraint):
    def __init__(self, relation, node_type=None):
        super().__init__("Incoming Edge", node_type=node_type)
        self.relation = relation

    def requirement(self, graph, node):
        for source, destination, edge in graph.in_edges(node, data=True):
            if edge['label'] == self.relation:
                return True
        return False
    
    def get_constraint_edges(self):
        edges = [self.relation]
        unique_edges = ["type"]
        for edge in edges:
            if edge not in unique_edges:
                unique_edges.append(edge)
        return unique_edges

    def get_constraint_values(self):
        return set()

    def get_constraint_sentence(self):
          if self.node_type is not None:
              return f"Nodes of type '{self.node_type}' must have an incoming edge with label '{self.relation}'"
          return f"Nodes must have an incoming edge with label '{self.relation}'"