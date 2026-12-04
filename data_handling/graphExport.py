from rdflib import Graph, URIRef, Literal, Namespace

EX = Namespace("http://example.org/edge/")

def export_to_turtle(graph):
    export_graph = Graph()

    label_to_uri = {}
    for u, v, data in graph.edges(data=True):
        label = data.get("label")
        pred_uri = data.get("predicate_uri")
        if label and pred_uri and label not in label_to_uri:
            label_to_uri[label] = pred_uri

    for source, destination, edge in graph.edges(data=True):
        label = edge.get("label", "relatedTo")
        edge_uri = edge.get("predicate_uri") or label_to_uri.get(label)

        source_uri = graph.nodes[source].get("uri")
        destination_uri = graph.nodes[destination].get("uri")

        subj = URIRef(source_uri) if source_uri else URIRef(f"http://example.org/resource/{source}")

        pred = URIRef(edge_uri) if edge_uri else URIRef(f"{EX}{label}")

        if destination_uri:
            obj = URIRef(destination_uri)
        else:
            obj = Literal(graph.nodes[destination].get("value", str(destination)))

        export_graph.add((subj, pred, obj))

    return export_graph.serialize(format="turtle")