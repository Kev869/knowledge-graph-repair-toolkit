from abc import ABC, abstractmethod

class BaseConstraint(ABC):

    def __init__(self, name, node_type=None):
        self.name = name
        self.node_type = node_type

    def requirement(self, graph, node):
        pass

    def satisfied(self, graph, node, type_dictionary):

        if self.node_type is None:
            return self.requirement(graph, node)

        node_types = type_dictionary.get(node, set())
        if self.node_type not in node_types:
            return True
        return self.requirement(graph, node)
    

    def violating_nodes(self, graph, type_dictionary, type_marker):
        violations = []
        for node in graph.nodes:
            if node in type_marker:
                continue
            if not self.satisfied(graph, node, type_dictionary):
                violations.append(node)
        return violations
    
    def get_constraint_edges(self):
        pass

    def get_constraint_values(self):
        pass

    def get_constraint_sentence(self):
            pass

    @staticmethod
    def data_value(graph, node):
        return graph.nodes[node].get("value")

    @staticmethod
    def out_targets(graph, node, label):
        return [v for _, v, data in graph.out_edges(node, data=True)
                if data.get("label") == label]