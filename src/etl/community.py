from __future__ import annotations
import networkx as nx
import pandas as pd
from typing import Dict, List
from networkx.algorithms.community import louvain_communities

def detect_communities(G: nx.Graph) -> List[List[str]]:
    # Use Louvain for modularity-based communities
    return louvain_communities(G, weight='amount')

def assign_communities(G: nx.Graph, communities: List[List[str]]) -> Dict[str, int]:
    node_to_community = {}
    for idx, comm in enumerate(communities):
        for node in comm:
            node_to_community[node] = idx
    nx.set_node_attributes(G, node_to_community, 'community')
    return node_to_community
