from constraints.baseConstraint import BaseConstraint

class PathExistenceConstraint(BaseConstraint):
    def __init__(self, path_labels, node_type=None):
        super().__init__(f"path_exists_{path_labels}", node_type=node_type)
        self.path_labels = path_labels

    def requirement(self, graph, node):
        node_list = {node}
        for label in self.path_labels:
            next_node_list = set()
            for current in node_list:
                next_node_list.update(self.out_targets(graph, current, label))
            node_list = next_node_list
            if not node_list:
                return False  # path broke before reaching the end
        return len(node_list) > 0
    
    
    def get_constraint_edges(self):
        edges = self.path_labels
        unique_edges = ["type"]
        for edge in edges:
            if edge not in unique_edges:
                unique_edges.append(edge)
        return unique_edges

    def get_constraint_values(self):
        return set()

    def get_constraint_sentence(self):
        if self.node_type is not None:
            return f"Nodes of type '{self.node_type}' must have a path that follows the following edge labels:" + " to ".join([f" '{edge}'" for edge in self.path_labels])
        return f"Nodes must have a path that follows the following edge labels:" + " to ".join([f" '{edge}'" for edge in self.path_labels])