from __future__ import annotations
import pickle
import json
import pandas as pd
from typing import Any

GRAPH_PATH = 'data/processed/graph.gpickle'
NODES_OUT = 'data/processed/neo4j_nodes.csv'
EDGES_OUT = 'data/processed/neo4j_edges.csv'


def safe_serialize(v: Any) -> Any:
    if v is None:
        return ''
    if isinstance(v, (str, int, float, bool)):
        return v
    try:
        return json.dumps(v, ensure_ascii=False)
    except Exception:
        return str(v)


def main():
    with open(GRAPH_PATH, 'rb') as f:
        G = pickle.load(f)
    nodes = []
    # create stable node id mapping; if node key is empty, generate synthetic id
    node_id_map = {}
    next_id = 1
    for n, attrs in G.nodes(data=True):
        raw_key = str(n) if n is not None else ''
        display_name = attrs.get('display_name') or attrs.get('name') or raw_key
        display_name = display_name if display_name is not None else ''
        # choose id: prefer a non-empty raw_key, else use normalized display_name, else synthetic
        if raw_key.strip():
            node_id = raw_key
        elif str(display_name).strip():
            # normalize display_name to a slug-like id
            node_id = re.sub(r"[^0-9A-Za-z_-]", "_", str(display_name)).strip('_')
            if not node_id:
                node_id = f"n{next_id}"
                next_id += 1
        else:
            node_id = f"n{next_id}"
            next_id += 1
        # ensure uniqueness
        original_node_id = node_id
        suffix = 1
        while node_id in node_id_map.values():
            node_id = f"{original_node_id}_{suffix}"
            suffix += 1
        node_id_map[n] = node_id
        labels = attrs.get('type', 'Node')
        country = attrs.get('country') or attrs.get('country_iso') or attrs.get('country_iso3') or ''
        parent = attrs.get('parent_slug', '')
        aliases = attrs.get('aliases', '')
        nodes.append({
            ':ID': node_id,
            'display_name': display_name,
            'type': labels,
            'country_iso': country,
            'parent_slug': safe_serialize(parent),
            'aliases': safe_serialize(aliases),
        })

    edges = []
    for u, v, attrs in G.edges(data=True):
        start = node_id_map.get(u) or node_id_map.get(str(u))
        end = node_id_map.get(v) or node_id_map.get(str(v))
        # fallback: if mapping failed, generate an id
        if not start:
            start = f"n{next_id}"
            node_id_map[u] = start
            next_id += 1
        if not end:
            end = f"n{next_id}"
            node_id_map[v] = end
            next_id += 1
        rel_type = attrs.get('type', 'TRANSFER')
        amount = attrs.get('amount', attrs.get('amount_transactions', ''))
        count = attrs.get('count', attrs.get('number_transactions', ''))
        begin = attrs.get('begin_date', '')
        end_date = attrs.get('end_date', '')
        corridor = attrs.get('corridor', '')
        quality = attrs.get('quality_flag', '')
        filer = attrs.get('filer_org_name_id', '')
        icij = attrs.get('icij_sar_id', '')
        edges.append({
            ':START_ID': start,
            ':END_ID': end,
            ':TYPE': rel_type,
            'amount': amount,
            'count': count,
            'begin_date': begin.isoformat() if hasattr(begin, 'isoformat') else begin,
            'end_date': end_date.isoformat() if hasattr(end_date, 'isoformat') else end_date,
            'corridor': corridor,
            'quality_flag': quality,
            'filer_org_name_id': filer,
            'icij_sar_id': icij,
        })

    pd.DataFrame(nodes).to_csv(NODES_OUT, index=False)
    pd.DataFrame(edges).to_csv(EDGES_OUT, index=False)
    print(f"Wrote {len(nodes)} nodes to {NODES_OUT}")
    print(f"Wrote {len(edges)} edges to {EDGES_OUT}")


if __name__ == '__main__':
    main()
