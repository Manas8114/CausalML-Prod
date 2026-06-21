import streamlit as st
import networkx as nx
from streamlit_agraph import agraph, Node, Edge, Config
import tempfile
import os

st.set_page_config(layout="wide", page_title="Causal DAG Editor")

st.title("Causal DAG Editor")

if "gml_content" not in st.session_state:
    try:
        with open("tests/fixtures/confounder_dag.gml", "r") as f:
            st.session_state["gml_content"] = f.read()
    except FileNotFoundError:
        st.session_state["gml_content"] = """graph [
  directed 1
  node [
    id 0
    label "T"
  ]
  node [
    id 1
    label "Y"
  ]
  edge [
    source 0
    target 1
  ]
]"""

st.subheader("Edit GML Directly")
new_gml = st.text_area("GML Content", value=st.session_state["gml_content"], height=300)
if new_gml != st.session_state["gml_content"]:
    st.session_state["gml_content"] = new_gml
    st.rerun()

try:
    fd, path = tempfile.mkstemp(suffix=".gml")
    with os.fdopen(fd, 'w') as f:
        f.write(st.session_state["gml_content"])
    
    G = nx.read_gml(path)
    os.remove(path)
    
    nodes = []
    edges = []
    
    for n in G.nodes:
        nodes.append(Node(id=n, label=n, size=25))
        
    for u, v in G.edges:
        edges.append(Edge(source=u, target=v))
        
    config = Config(
        width=800,
        height=400,
        directed=True,
        physics=True,
        hierarchical=False
    )
    
    st.subheader("DAG Visualization")
    return_value = agraph(nodes=nodes, edges=edges, config=config)
    
except Exception as e:
    st.error(f"Error parsing GML: {e}")

st.subheader("Output")
st.code(st.session_state["gml_content"], language="text")
