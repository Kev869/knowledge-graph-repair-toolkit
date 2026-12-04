import itertools


class SupersetRepair:

    def __init__(self, constraints, type_marker, fresh_values=("__Placeholder 1__", "__Placeholder 2__"),
                 type_label="type"):
        self.constraints = constraints
        self.fresh_values = fresh_values
        self.type_label = type_label
        self.type_marker = type_marker

    def get_relevant_labels(self):
        labels = set()
        for c in self.constraints:
            labels.update(c.get_constraint_edges())
        labels.add(self.type_label)
        return labels

    def get_relevant_values(self):
        values = set()
        for c in self.constraints:
            values.update(c.get_constraint_values())
        values.update(self.fresh_values)
        return values

    def build_type_index(self, graph):
        index = {}
        for node in graph.nodes():
            index[node] = {
                graph.nodes[t]["value"]
                for _, t, data in graph.out_edges(node, data=True)
                if data.get("label") == self.type_label
            }
        return index

    def build_maximal_graph(self, graph, relevant_labels):
        h = graph.copy()
        existing_values = {graph.nodes[n]["value"] for n in graph.nodes()}
        needed_values = self.get_relevant_values() - existing_values
        all_new_values = needed_values | set(self.fresh_values)

        sorted_new_values = sorted(all_new_values)

        fresh_node_ids = set()
        for i, val in enumerate(sorted_new_values):
            node_id = f"_fresh_{i}"
            h.add_node(node_id, value=val, uri=f"http://example.org/resource/{node_id}")
            fresh_node_ids.add(node_id)

        all_nodes = sorted(h.nodes())
        source_nodes = [n for n in all_nodes if n not in self.type_marker]

        sorted_labels = sorted(relevant_labels)

        for u in source_nodes:
            for v in all_nodes:
                existing_labels = {
                    data["label"] for _, target, data in h.out_edges(u, data=True)
                    if target == v
                }
                for label in sorted_labels:
                    if label in existing_labels:
                        continue
                    if label == self.type_label and u not in fresh_node_ids:
                        continue
                    h.add_edge(u, v, label=label)

        return h

    def diagnose(self, graph, type_dict, type_marker):
        report = {}
        for constraint in self.constraints:
            violators = constraint.violating_nodes(graph, type_dict, type_marker)
            if violators:
                report[constraint.name] = violators
        return report

    def constraints_satisfied(self, graph, type_dict, type_marker):
        for constraint in self.constraints:
            if constraint.violating_nodes(graph, type_dict, type_marker):
                return False
        return True

    def repair(self, graph):
        if not self.constraints:
            return graph.copy()

        type_dict = self.build_type_index(graph)
        if self.constraints_satisfied(graph, type_dict, self.type_marker):
            return graph.copy()

        relevant_labels = self.get_relevant_labels()
        max_graph = self.build_maximal_graph(graph, relevant_labels)

        iteration = 0
        while True:
            iteration += 1
            type_dict = self.build_type_index(max_graph)
            violators = set()
            for constraint in self.constraints:
                violators.update(constraint.violating_nodes(max_graph, type_dict, self.type_marker))
            
            if not violators:
                break
            keep = set(max_graph.nodes()) - violators
            max_graph = max_graph.subgraph(keep).copy()

        if not set(graph.nodes()).issubset(set(max_graph.nodes())):
            return None

        added_edges = [
            (u, v, key, data) for u, v, key, data in max_graph.edges(keys=True, data=True)
            if not (graph.has_edge(u, v) and any(
                d.get("label") == data.get("label")
                for d in dict(graph.get_edge_data(u, v)).values()
            ))
        ]
        added_edges.sort(key=lambda e: (e[0], e[1], e[3].get("label", "")))

       
        kept_count = 0
        type_dict = self.build_type_index(max_graph)

        for iter_count, (u, v, key, data) in enumerate(added_edges):
            if not max_graph.has_edge(u, v, key):
                continue
            max_graph.remove_edge(u, v, key)

            if data.get("label") == self.type_label:
                type_dict = self.build_type_index(max_graph)

            if not self.constraints_satisfied(max_graph, type_dict, self.type_marker):
                max_graph.add_edge(u, v, key=key, **data)
                kept_count += 1

        return max_graph