from __future__ import annotations
import networkx as nx
from typing import Dict, Tuple, List

def build_graph(transactions: List[Dict]) -> nx.Graph:
    G = nx.Graph()
    for tx in transactions:
        origin = tx['originator_bank_slug']
        beneficiary = tx['beneficiary_bank_slug']
        G.add_node(origin, type='Institution', country=tx['originator_iso'])
        G.add_node(beneficiary, type='Institution', country=tx['beneficiary_iso'])
        G.add_edge(origin, beneficiary, 
                   amount=tx['amount_transactions'],
                   count=tx['number_transactions'],
                   begin_date=tx['begin_date'],
                   end_date=tx['end_date'],
                   corridor=f"{tx['originator_iso']}-{tx['beneficiary_iso']}",
                   quality_flag=tx.get('quality_flag', 'ok'))
    return G
