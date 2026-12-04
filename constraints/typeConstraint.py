from constraints.baseConstraint import BaseConstraint

class TypeConstraint(BaseConstraint):
  def __init__(self, relation_name, destination_type, node_type=None):
    super().__init__(f"type_constraint_{relation_name}_to_{destination_type}",
                        node_type=node_type)
    self.relation = relation_name
    self.required_type = destination_type
      
  def requirement(self,graph,node):
    for source,destination,edge in graph.out_edges(node, data=True):
      if edge['label']==self.relation:
          target_types = {
                self.data_value(graph, t)
                for t in self.out_targets(graph, destination, "type")
            }
          if self.required_type in target_types:
              return True
    return False
  
  def get_constraint_edges(self):
    edges = [self.relation]
    unique_edges = ["type"]
    for edge in edges:
        if edge not in unique_edges:
            unique_edges.append(edge)
    return unique_edges

  def get_constraint_values(self):
     return set()

  def get_constraint_sentence(self):
      if self.node_type is not None:
          return f"An outgoing edge with label '{self.relation}' must point to a node of type '{self.required_type}' for nodes of type '{self.node_type}'"
      return f"An outgoing edge with label '{self.relation}' must point to a node of type '{self.required_type}'"