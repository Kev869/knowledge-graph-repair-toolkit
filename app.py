import streamlit as st
import os
import time
from data_handling.graphExport import export_to_turtle
from data_handling.graphImport import GraphImporter
from constraints.typeConstraint import TypeConstraint
from constraints.hasOutgoingEdgeConstraint import HasOutgoingEdge
from constraints.hasIncomingEdgeConstraint import HasIncomingEdge
from constraints.atLeastOneEdgeRequiredConstraint import AtLeastOneEdgeRequiredConstraint
from constraints.edgesRequiredConstraint import EdgesRequiredConstraint
from constraints.edgeValueConstraint import EdgeValueConstraint
from constraints.pathExistenceConstraint import PathExistenceConstraint
from constraints.pathValueEqualityConstraint import PathValueEqualityConstraint
from constraints.pathValueInequalityConstraint import PathValueInequalityConstraint
from repairs.subsetRepair import SubsetRepair
from repairs.supersetRepair import SupersetRepair
from evaluation.evaluationMetrics import EvaluationMetrics

st.title("Knowledge Graph Repair Toolkit")

if "graph" not in st.session_state:
    st.session_state.graph = None

if "graph_edges" not in st.session_state:
    st.session_state.graph_edges = None

if "graph_nodes" not in st.session_state:
    st.session_state.graph_nodes = None

if "graph_type_markers" not in st.session_state:
    st.session_state.graph_type_markers = None

if "built_constraints" not in st.session_state:
    st.session_state.built_constraints = []

if "repair_mode" not in st.session_state:
    st.session_state.repair_mode = None

if "repaired_graph" not in st.session_state:
    st.session_state.repaired_graph = None

if "repair_time" not in st.session_state:
    st.session_state.repair_time = None

if "repair_failure" not in st.session_state:
    st.session_state.repair_failure = None

if "constraint_slots" not in st.session_state:
    st.session_state.constraint_slots = [0] 
if "next_slot_id" not in st.session_state:
    st.session_state.next_slot_id = 1 


graph_edges = set()
graph_nodes = set()
st.header("1. Upload Knowledge Graph")
input_file = st.file_uploader("Select a KG in .ttl format", type=["ttl"])
if input_file is None and st.session_state.graph is not None:
    st.session_state.graph = None
    st.session_state.graph_edges = []
    st.session_state.graph_nodes = []
    st.session_state.graph_type_markers= []
    st.session_state.built_constraints = []
    st.session_state.repaired_graph = None
    st.session_state.constraint_slots = [0]
    st.session_state.next_slot_id = 1
    st.session_state.repair_failure = None
    st.rerun()

if input_file is not None:
    os.makedirs("outputs", exist_ok=True)
    with open("outputs/_uploaded.ttl", "wb") as f:
        f.write(input_file.getbuffer())
    graph, graph_edges, graph_nodes, graph_type_markers = GraphImporter("outputs/_uploaded.ttl").load_graph()
    st.session_state.graph = graph
    st.session_state.graph_edges = graph_edges
    st.session_state.graph_nodes = graph_nodes
    st.session_state.graph_type_markers = graph_type_markers

if st.session_state.graph is not None:
    graph = st.session_state.graph
    graph_edges = st.session_state.graph_edges
    graph_nodes = st.session_state.graph_nodes
    st.success("Loaded graph: " + str(graph))

    constraints = ["Type Constraint",
                   "Has Outgoing Edge Constraint",
                   "Has Incoming Edge Constraint",
                   "All Edges Required Constraint",
                   "One of Edge Constraint",
                   "Edge Points to Values Constraint",
                   "Path Existence Constraint",
                   "Paths gives same Value Constraint",
                   "Paths gives Different Value Constraint"]

    st.header("2. Select Repair Type")
    mode = st.radio("Repair Type", ["Subset", "Superset"])
    st.session_state.repair_mode = mode

    st.header("3. Select Constraints")

    form_values = {}

    constraint_count = 1
    for slot_id in st.session_state.constraint_slots:
        
        st.subheader(f"Constraint slot {constraint_count}")
        constraint_count += 1
        constraint = st.selectbox(
            "Constraint type",
            constraints,
            key=f"slot{slot_id}_type",
        )

        values = {}
        if constraint == "Type Constraint":
            values["relation"] = st.selectbox("Select Edge", graph_edges, key=f"slot{slot_id}_relation")
            values["destination_type"] = st.selectbox("Select Destination Node Type", graph_nodes, key=f"slot{slot_id}_destination_type")
            values["node_type"] = st.selectbox("Restrict to Node Type (optional)", options=[None] + sorted(graph_nodes), index=0, format_func=lambda x: "None" if x is None else x, key=f"slot{slot_id}_node_type")

        elif constraint == "Has Outgoing Edge Constraint":
            values["relation"] = st.selectbox("Enter the Mandatory Outgoing Edge", graph_edges, key=f"slot{slot_id}_relation")
            values["node_type"] = st.selectbox("Restrict to Node Type (optional)", options=[None] + sorted(graph_nodes), index=0, format_func=lambda x: "None" if x is None else x, key=f"slot{slot_id}_node_type")

        elif constraint == "Has Incoming Edge Constraint":
            values["relation"] = st.selectbox("Enter the Mandatory Incoming Edge", graph_edges, key=f"slot{slot_id}_relation")
            values["node_type"] = st.selectbox("Restrict to Node Type (optional)", options=[None] + sorted(graph_nodes), index=0, format_func=lambda x: "None" if x is None else x, key=f"slot{slot_id}_node_type")

        elif constraint == "All Edges Required Constraint":
            values["mandatory_edges"] = st.multiselect("Select the Mandatory Edges", graph_edges, key=f"slot{slot_id}_mandatory_edges")
            values["node_type"] = st.selectbox("Restrict to Node Type (optional)", options=[None] + sorted(graph_nodes), index=0, format_func=lambda x: "None" if x is None else x, key=f"slot{slot_id}_node_type")

        elif constraint == "One of Edge Constraint":
            values["acceptable_edges"] = st.multiselect("Select the Edges of which at least one must be present for the node to be valid", graph_edges, key=f"slot{slot_id}_acceptable_edges")
            values["node_type"] = st.selectbox("Restrict to Node Type (optional)", options=[None] + sorted(graph_nodes), index=0, format_func=lambda x: "None" if x is None else x, key=f"slot{slot_id}_node_type")

        elif constraint == "Edge Points to Values Constraint":
            values["relation"] = st.selectbox("Select the Edge for which this constraint accounts for", graph_edges, key=f"slot{slot_id}_relation")
            input_values = st.text_input("Enter the Possible Values to which the edge must point (comma-separated)", key=f"slot{slot_id}_values")
            values["values"] = [value.strip() for value in input_values.split(",") if value.strip() != ""]
            values["node_type"] = st.selectbox("Restrict to Node Type (optional)", options=[None] + sorted(graph_nodes), index=0, format_func=lambda x: "None" if x is None else x, key=f"slot{slot_id}_node_type")

        elif constraint == "Path Existence Constraint":
            path_length = st.number_input(
                "Path Length", min_value=1, max_value=6, value=2, key=f"slot{slot_id}_path_length"
            )
            path = []
            for i in range(path_length):
                edge = st.selectbox(f"Specify Edge {i+1} of the Path", graph_edges, key=f"slot{slot_id}_path_{i}")
                path.append(edge)
            values["path"] = path
            values["node_type"] = st.selectbox("Restrict to Node Type (optional)", options=[None] + sorted(graph_nodes), index=0, format_func=lambda x: "None" if x is None else x, key=f"slot{slot_id}_node_type")

        elif constraint == "Paths gives same Value Constraint":
            path_a_length = st.number_input("Select Path A Length", min_value=1, max_value=6, value=2, key=f"slot{slot_id}_path_a_length")
            path_a = []
            for i in range(path_a_length):
                edge = st.selectbox(f"Specify Edge {i+1} of Path A", graph_edges, key=f"slot{slot_id}_path_a_{i}")
                path_a.append(edge)

            path_b_length = st.number_input("Select Path B Length", min_value=1, max_value=6, value=2, key=f"slot{slot_id}_path_b_length")
            path_b = []
            for i in range(path_b_length):
                edge = st.selectbox(f"Specify Edge {i+1} of Path B", graph_edges, key=f"slot{slot_id}_path_b_{i}")
                path_b.append(edge)

            values["path_a"] = path_a
            values["path_b"] = path_b
            values["node_type"] = st.selectbox("Restrict to Node Type (optional)", options=[None] + sorted(graph_nodes), index=0, format_func=lambda x: "None" if x is None else x, key=f"slot{slot_id}_node_type")

        elif constraint == "Paths gives Different Value Constraint":
            path_a_length = st.number_input("Select Path A Length", min_value=1, max_value=6, value=2, key=f"slot{slot_id}_path_a_length")
            path_a = []
            for i in range(path_a_length):
                edge = st.selectbox(f"Specify Edge {i+1} of Path A", graph_edges, key=f"slot{slot_id}_path_a_{i}")
                path_a.append(edge)

            path_b_length = st.number_input("Select Path B Length", min_value=1, max_value=6, value=2, key=f"slot{slot_id}_path_b_length")
            path_b = []
            for i in range(path_b_length):
                edge = st.selectbox(f"Specify Edge {i+1} of Path B", graph_edges, key=f"slot{slot_id}_path_b_{i}")
                path_b.append(edge)

            values["path_a"] = path_a
            values["path_b"] = path_b
            values["node_type"] = st.selectbox("Restrict to Node Type (optional)", options=[None] + sorted(graph_nodes), index=0, format_func=lambda x: "None" if x is None else x, key=f"slot{slot_id}_node_type")

        form_values[slot_id] = (constraint, values)
        
        if len(st.session_state.constraint_slots) > 1:
            if st.button("Remove this constraint", key=f"slot{slot_id}_remove"):
                st.session_state.constraint_slots.remove(slot_id)
                st.rerun()
        st.markdown("---")

    if st.button("+ Add Another Constraint"):
        st.session_state.constraint_slots.append(st.session_state.next_slot_id)
        st.session_state.next_slot_id += 1
        st.rerun()
    

    st.header("4. Confirm Constraints")
    if st.button("Submit Constraints"):
        st.session_state.built_constraints = []

        for slot_id, (constraint, values) in form_values.items():
            if constraint == "Type Constraint":
                obj = TypeConstraint(
                    relation_name=values["relation"],
                    destination_type=values["destination_type"],
                    node_type=values["node_type"]
                )
            elif constraint == "Has Outgoing Edge Constraint":
                obj = HasOutgoingEdge(values["relation"], node_type=values["node_type"])
            elif constraint == "Has Incoming Edge Constraint":
                obj = HasIncomingEdge(values["relation"], node_type=values["node_type"])
            elif constraint == "All Edges Required Constraint":
                obj = EdgesRequiredConstraint(values["mandatory_edges"], node_type=values["node_type"])
            elif constraint == "One of Edge Constraint":
                obj = AtLeastOneEdgeRequiredConstraint(values["acceptable_edges"], node_type=values["node_type"])
            elif constraint == "Edge Points to Values Constraint":
                obj = EdgeValueConstraint(values["relation"], values["values"], node_type=values["node_type"])
            elif constraint == "Path Existence Constraint":
                obj = PathExistenceConstraint(values["path"], node_type=values["node_type"])
            elif constraint == "Paths gives same Value Constraint":
                obj = PathValueEqualityConstraint(values["path_a"], values["path_b"], node_type=values["node_type"])
            elif constraint == "Paths gives Different Value Constraint":
                obj = PathValueInequalityConstraint(values["path_a"], values["path_b"], node_type=values["node_type"])
            st.session_state.built_constraints.append(obj)
        st.success(f"{len(st.session_state.built_constraints)} constraints confirmed.")

repair_time = None
if st.session_state.built_constraints:
    st.write("Confirmed constraints:")
    constraint_count = 1
    for obj in st.session_state.built_constraints:
        st.write(f"{constraint_count}. {obj.get_constraint_sentence()}")
        constraint_count += 1

    if st.session_state.repair_mode == "Subset":
        st.header("5. Run Subset Repair")
        if st.button("Run Subset Repair"):
            sub_repair = SubsetRepair(st.session_state.built_constraints,st.session_state.graph_type_markers)
            start_time = time.perf_counter()
            repaired_graph = sub_repair.repair(st.session_state.graph)
            if repaired_graph is None:
                st.session_state.repair_failure = True
            end_time = time.perf_counter()
            st.session_state.repair_time = end_time - start_time
            st.session_state.repaired_graph = repaired_graph
    else:
        st.header("5. Run Superset Repair")
        if st.button("Run Superset Repair"):
            super_repair = SupersetRepair(st.session_state.built_constraints,st.session_state.graph_type_markers)
            start_time = time.perf_counter()
            repaired_graph = super_repair.repair(st.session_state.graph)
            if repaired_graph is None:
                st.session_state.repair_failure = True
            end_time = time.perf_counter()
            st.session_state.repair_time = end_time - start_time
            st.session_state.repaired_graph = repaired_graph

if st.session_state.repaired_graph is not None:
    st.header("6. Repair Results")
    st.success("Repair completed.")
    metrics = EvaluationMetrics(st.session_state.graph, st.session_state.repaired_graph, st.session_state.built_constraints, st.session_state.repair_time, st.session_state.graph_type_markers)
    st.write("Evaluation Metrics:")
    st.write(f"Repair Time: {metrics.getRepairTime():.4f} seconds")
    st.write("Violation Count:" + str(metrics.getViolationCount()))
    original_size, repaired_size, original_edge_count, repaired_edge_count = metrics.getSizeCounts()
    st.write(f"Original Size: {original_size}, Repaired Size: {repaired_size}")
    st.write(f"Original Edge Count: {original_edge_count}, Repaired Edge Count: {repaired_edge_count}")
    export_data = export_to_turtle(st.session_state.repaired_graph)
    st.download_button(
        label="Download Repaired KG (Turtle)",
        data=export_data,
        file_name="repaired_graph.ttl",
        mime="text/turtle",
    )

if st.session_state.repair_failure is not None:
    st.header("Repair Failed Please Try Again")