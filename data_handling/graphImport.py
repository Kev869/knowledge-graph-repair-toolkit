from rdflib import Graph
import networkx as nx
from rdflib import URIRef, Literal, BNode
from rdflib.namespace import split_uri, RDF


class GraphImporter:
    def __init__(self, file_path):
        self.file_path = file_path
        self.rdf_graph = Graph()
        self._literal_counter = 0
        self.edges = set()
        self.node_types = set()

    def resolve_node(self, term):
        if isinstance(term, Literal):
            self._literal_counter += 1
            node_id = f"_lit_{self._literal_counter}"
            value = str(term)
            return node_id, value

        elif isinstance(term, BNode):
            node_id = f"_bnode_{term}"
            return node_id, node_id

        else:
            uri = str(term)
            try:
                _, local = split_uri(term)
            except Exception:
                local = uri.split("/")[-1]
            return uri, local

    def load_graph(self):
        self.rdf_graph.parse(self.file_path, format="turtle")
        G = nx.MultiDiGraph()

        incoming_labels = {} 

        for source, relation, target in self.rdf_graph:
            source_id, source_val = self.resolve_node(source)
            target_id, target_val = self.resolve_node(target)

            if str(relation) == str(RDF.type):
                edge_label = "type"
                self.node_types.add(target_val)
            else:
                try:
                    _, edge_label = split_uri(relation)
                except Exception:
                    edge_label = str(relation).split("/")[-1]

            if source_id not in G:
                G.add_node(source_id, value=source_val, uri=str(source))
            if target_id not in G:
                G.add_node(target_id, value=target_val,
                        uri=str(target) if not isinstance(target, Literal) else None)

            G.add_edge(source_id, target_id, label=edge_label, predicate_uri=str(relation))
            self.edges.add(edge_label)

            incoming_labels.setdefault(target_id, set()).add(edge_label)

        type_marker_nodes = {
            node_id for node_id, labels in incoming_labels.items()
            if labels == {"type"}
        }

        return G, self.edges, self.node_types, type_marker_nodes