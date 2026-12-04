from constraints.baseConstraint import BaseConstraint

class EdgesRequiredConstraint(BaseConstraint):
    def __init__(self, required_edges, node_type=None):
        super().__init__("Edges Required", node_type=node_type)
        self.required_edges = required_edges

    def requirement(self, graph, node):
        present = {edge['label'] for source, destination, edge in graph.out_edges(node, data=True)}
        return set(self.required_edges).issubset(present)

    def get_constraint_edges(self):
        edges = self.required_edges
        unique_edges = ["type"]
        for edge in edges:
            if edge not in unique_edges:
                unique_edges.append(edge)
        return unique_edges

    def get_constraint_values(self):
            return set()


    def get_constraint_sentence(self):
        if self.node_type is not None:
            return f"Nodes of type '{self.node_type}' must have outgoing edges with all of the following labels:"+", ".join([f" '{edge}'" for edge in self.required_edges])
        return f"Nodes must have outgoing edges with all of the following labels:"+ ", ".join([f" '{edge}'" for edge in self.required_edges])