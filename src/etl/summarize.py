from __future__ import annotations
import networkx as nx
from typing import Dict, List

def summarize_community(G: nx.Graph, community_nodes: List[str]) -> Dict:
    subgraph = G.subgraph(community_nodes)
    total_amount = sum(e[2].get('amount', 0) for e in subgraph.edges(data=True))
    total_count = sum(e[2].get('count', 0) for e in subgraph.edges(data=True))
    top_hubs = sorted(subgraph.degree, key=lambda x: x[1], reverse=True)[:5]
    return {
        'total_amount': total_amount,
        'total_count': total_count,
        'top_hubs': [n for n, _ in top_hubs],
        'num_nodes': len(subgraph.nodes),
        'num_edges': len(subgraph.edges)
    }
