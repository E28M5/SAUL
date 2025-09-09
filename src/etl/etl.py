from __future__ import annotations
import argparse
import os
import re
import math
import pandas as pd
import networkx as nx
import pickle
from normalize import normalize_bank_name, normalize_country, parse_date
from graph_build import build_graph
from community import detect_communities, assign_communities
from summarize import summarize_community

def main(input_csv: str, output_dir: str):
    df = pd.read_csv(input_csv, encoding='latin1')
    os.makedirs(output_dir, exist_ok=True)

    # candidate amount column names to try (in order)
    amount_candidates = [
        c for c in ['amount_transactions', 'amount', 'amount_total', 'total_amount', 'amount_usd'] if c in df.columns
    ]
    print(f"Amount candidate columns found: {amount_candidates}")

    def safe_parse_amount(val):
        if val is None or (isinstance(val, float) and math.isnan(val)):
            return None
        # if already numeric
        if isinstance(val, (int, float)):
            try:
                return float(val)
            except Exception:
                return None
        s = str(val).strip()
        if s == '':
            return None
        # parentheses indicate negative values like (1,234.56)
        is_negative = False
        if s.startswith('(') and s.endswith(')'):
            is_negative = True
            s = s[1:-1]
        # remove currency symbols and spaces
        s = re.sub(r'[\$€£¥\s\u00A0]', '', s)
        # common thousands separator commas
        if ',' in s and '.' in s:
            # assume commas are thousands separators -> remove commas
            s = s.replace(',', '')
        elif ',' in s and '.' not in s:
            # possibly european decimal (e.g. 1.234,56) or simple comma thousands (1,234)
            # try removing dots and swapping comma to dot
            s_try = s.replace('.', '').replace(',', '.')
            try:
                v = float(s_try)
                return -v if is_negative else v
            except Exception:
                # fall back to removing commas
                s = s.replace(',', '')
        else:
            s = s
        # remove any remaining non-numeric characters except dot and minus and e/E
        s = re.sub(r'[^0-9\.\-eE\+]', '', s)
        try:
            v = float(s)
            return -v if is_negative else v
        except Exception:
            return None
    transactions = []
    skipped = 0
    skipped_rows = []
    for _, row in df.iterrows():
        # try configured candidate columns first, then any numeric-like fallback
        amount = None
        for col in amount_candidates:
            amount = safe_parse_amount(row.get(col))
            if amount is not None:
                break
        # if still None, try to detect any column with numeric-looking values
        if amount is None:
            for col in df.columns:
                if col in ['originator_bank', 'beneficiary_bank', 'originator_country', 'beneficiary_country', 'begin_date', 'end_date']:
                    continue
                amount = safe_parse_amount(row.get(col))
                if amount is not None:
                    print(f"Using fallback column '{col}' for amount parsing")
                    break
        if amount is None or amount == 0:
            skipped += 1
            skipped_rows.append(row.to_dict())
            continue
        tx = {
            'originator_bank_slug': normalize_bank_name(row.get('originator_bank', '')),
            'beneficiary_bank_slug': normalize_bank_name(row.get('beneficiary_bank', '')),
            'originator_iso': normalize_country(row.get('originator_iso', ''), row.get('originator_country', '')),
            'beneficiary_iso': normalize_country(row.get('beneficiary_iso', ''), row.get('beneficiary_country', '')),
            'amount_transactions': amount,
            'number_transactions': row.get('number_transactions', 0),
            'begin_date': parse_date(row.get('begin_date', '')),
            'end_date': parse_date(row.get('end_date', '')),
            'quality_flag': 'ok'  # Add more flags as needed
        }
        transactions.append(tx)
    print(f"Loaded {len(transactions)} valid transactions. Skipped {skipped} rows with missing or zero amount.")
    if skipped_rows:
        try:
            pd.DataFrame(skipped_rows).to_csv(f"{output_dir}/skipped_rows_sample.csv", index=False)
            print(f"Wrote sample of skipped rows to {output_dir}/skipped_rows_sample.csv")
        except Exception:
            pass
    G = build_graph(transactions)
    if G.number_of_edges() == 0:
        print("No valid edges in the graph. Check your data for valid transactions.")
        return
    total_amount = sum([G.edges[e].get('amount', 0) for e in G.edges])
    if total_amount == 0:
        print("All edge weights are zero. Community detection will fail. Check your data.")
        return
    communities = detect_communities(G)
    assign_communities(G, communities)
    # Summarize and export
    summaries = [summarize_community(G, comm) for comm in communities]
    pd.DataFrame(summaries).to_json(f"{output_dir}/community_summaries.jsonl", orient='records', lines=True)
    # write graph using pickle for compatibility
    with open(f"{output_dir}/graph.gpickle", 'wb') as gf:
        pickle.dump(G, gf)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--input_csv', required=True)
    parser.add_argument('--output_dir', required=True)
    args = parser.parse_args()
    main(args.input_csv, args.output_dir)
