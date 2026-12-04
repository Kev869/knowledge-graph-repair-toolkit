class EvaluationMetrics:
  def __init__(self, original_graph, repaired_graph, constraints, repair_time, type_marker):
    self.original = original_graph
    self.repaired = repaired_graph
    self.constraints = constraints
    self.repaired_time = repair_time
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
  
  def getViolationCount(self):
    type_index = self.build_type_index(self.original)
    violation_count=0
    for constraint in self.constraints:
        violation_count+= len(constraint.violating_nodes(self.original,type_index, self.type_marker))
    return violation_count
  
  def getSizeCounts(self):
    original_size = self.original.number_of_nodes()
    repaired_size = self.repaired.number_of_nodes()

    original_edge_count = self.original.number_of_edges()
    repaired_edge_count = self.repaired.number_of_edges()
    return original_size, repaired_size, original_edge_count, repaired_edge_count

  def getRepairTime(self):
    return self.repaired_time