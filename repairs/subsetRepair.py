class SubsetRepair:
    def __init__(self, constraints, type_marker):
        self.constraints = constraints
        self.type_marker = type_marker

    def build_type_index(self, graph):
        index = {}
        for node in graph.nodes():
            index[node] = {
                graph.nodes[t]["value"]
                for s, t, edge in graph.out_edges(node, data=True)
                if edge.get("label") == "type"
            }
        return index
    
    def repair(self, graph):
        while True:
            type_dict = self.build_type_index(graph)
            violators = set()
            for constraint in self.constraints:
                violators.update(constraint.violating_nodes(graph, type_dict, self.type_marker))
            if not violators:
                break
            keep = set(graph.nodes()) - violators
            graph = graph.subgraph(keep).copy()
        return graph
    