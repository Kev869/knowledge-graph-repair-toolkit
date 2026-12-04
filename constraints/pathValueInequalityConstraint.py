from constraints.baseConstraint import BaseConstraint

class PathValueInequalityConstraint(BaseConstraint):
    def __init__(self, path_a, path_b, node_type=None):
        super().__init__(f"path_neq_{path_a}!={path_b}", node_type=node_type)
        self.path_a = path_a
        self.path_b = path_b

    def _follow_path(self, graph, node, labels):
        node_list = {node}
        for label in labels:
            next_node_list = set()
            for current in node_list:
                next_node_list.update(self.out_targets(graph, current, label))
            node_list = next_node_list
            if not node_list:
                break
        return node_list

    def requirement(self, graph, node):
        endpoints_a = self._follow_path(graph, node, self.path_a)
        endpoints_b = self._follow_path(graph, node, self.path_b)

        values_a = {self.data_value(graph, n) for n in endpoints_a}
        values_b = {self.data_value(graph, n) for n in endpoints_b}

        # Check if any value in b is different to a
        for va in values_a:
            for vb in values_b:
                if va != vb:
                    return True
        return False
    
    def get_constraint_edges(self):
        edges = []

        edges.extend(self.path_a)
        edges.extend(self.path_b)

        unique_edges = ["type"]
        for edge in edges:
            if edge not in unique_edges:
                unique_edges.append(edge)
        return unique_edges

    def get_constraint_values(self):
            return set()

    def get_constraint_sentence(self):
        if self.node_type is not None:
            return f"All Nodes of type '{self.node_type}' must have at least one node reachable via edge labels:"+" to ".join([f" '{edge}'" for edge in self.path_a]) + " that has a different value than at least one node reachable via edge labels:"+" to ".join([f" '{edge}'" for edge in self.path_b])
        return f"All Nodes must have at least one node reachable via edge labels:"+" to ".join([f" '{edge}'" for edge in self.path_a]) + " that has a different value than at least one node reachable via edge labels:"+" to ".join([f" '{edge}'" for edge in self.path_b])