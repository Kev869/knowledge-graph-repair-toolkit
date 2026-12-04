from constraints.baseConstraint import BaseConstraint

class AtLeastOneEdgeRequiredConstraint(BaseConstraint):
    def __init__(self, acceptable_edges, node_type=None):
        super().__init__("At Least One Edge Required", node_type=node_type)
        self.acceptable_edges = acceptable_edges

    def requirement(self, graph, node):
        present = {edge['label'] for source, destination, edge in graph.out_edges(node, data=True)}
        return any(label in present for label in self.acceptable_edges)
    
    def get_constraint_edges(self):
        edges = self.acceptable_edges
        unique_edges = ["type"]
        for edge in edges:
            if edge not in unique_edges:
                unique_edges.append(edge)
        return unique_edges

    def get_constraint_values(self):
            return set()

    def get_constraint_sentence(self):
        if self.node_type is not None:
            return f"All Nodes of type '{self.node_type}' must have at least one outgoing edge with a label of "+ " or ".join([f" '{edge}'" for edge in self.acceptable_edges])
        return f"All Nodes must have at least one outgoing edge with a label of"+ " or ".join([f" '{edge}'" for edge in self.acceptable_edges])