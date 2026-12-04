from constraints.baseConstraint import BaseConstraint

class EdgeValueConstraint(BaseConstraint):
    def __init__(self, relation, required_values, node_type=None):
        super().__init__("Edge Value", node_type=node_type)
        self.relation = relation
        self.required_values = required_values

    def requirement(self, graph, node):
        for source, destination, edge in graph.out_edges(node, data=True):
            if edge['label'] == self.relation:
                if self.data_value(graph, destination) in self.required_values:
                    return True
        return False
    
    def get_constraint_edges(self):
        edges = [self.relation]
        unique_edges = ["type"]
        for edge in edges:
            if edge not in unique_edges:
                unique_edges.append(edge)
        return edges

    def get_constraint_values(self):
            return set(self.required_values)

    def get_constraint_sentence(self):
        if self.node_type is not None:
            return f"For any node of type '{self.node_type}', any instance of an outgoing edge with label '{self.relation}' must point to a node with a value of"+ " or ".join([f" '{value}'" for value in self.required_values])
        return f"Any instance of the outgoing edge with label '{self.relation}' must point to a node with a value of" + " or ".join([f" '{value}'" for value in self.required_values])