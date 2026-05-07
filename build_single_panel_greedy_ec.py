#!/usr/bin/env python3
"""
Universal EC-based greedy set-cover panel selection for individual taxonomic panels.

Usage:
    python3 build_single_panel_greedy_ec.py \
        --panel iterative_cluster_rhizaria \
        --umbrella primer_project/18S_subset/umbrella_output/08_Rhizaria_umbrella.fna \
        --id-map blast_db/eukcensus_id_map.tsv \
        --output iterative_cluster_rhizaria/results/greedy_top30_ec_v2.csv \
        --top-n 30 \
        --min-spec 80.0
"""

import argparse
import csv
import glob
import os
import sys
from collections import defaultdict
from typing import Dict, List, Set, Tuple

csv.field_size_limit(sys.maxsize)


def load_umbrella_ec_ids(umbrella_fna: str, id_map_file: str) -> Set[str]:
    """Load target EC IDs from umbrella FASTA file."""
    # Load original IDs from umbrella
    umbrella_orig = set()
    with open(umbrella_fna) as fh:
        for line in fh:
            if line.startswith('>'):
                # Extract first part before | or space
                orig_id = line[1:].split('|')[0].split()[0].strip()
                umbrella_orig.add(orig_id)
    
    # Map to EC IDs
    orig_to_ec = {}
    with open(id_map_file) as fh:
        for row in csv.DictReader(fh, delimiter='\t'):
            orig = row['original_id']
            ec = row['short_id'].replace('lcl|', '')
            orig_to_ec[orig] = ec
    
    umbrella_ec = {orig_to_ec[o] for o in umbrella_orig if o in orig_to_ec}
    
    print(f"Loaded {len(umbrella_ec):,} EC IDs from umbrella file", file=sys.stderr)
    print(f"  (from {len(umbrella_orig):,} original IDs)", file=sys.stderr)
    
    return umbrella_ec


def extract_ec_hits(shared_ids_str: str, umbrella_ec: Set[str]) -> Set[str]:
    """Extract EC IDs from shared_subject_ids field."""
    if not shared_ids_str:
        return set()
    
    ec_hits = set()
    for item in shared_ids_str.split(';'):
        item = item.strip()
        if item.startswith('EC') and len(item) >= 9:
            # Extract EC0XXXXXXX
            ec_id = item[:9] if item[2:9].isdigit() else item.split('|')[0]
            if ec_id in umbrella_ec:
                ec_hits.add(ec_id)
    
    return ec_hits


def collect_candidates(panel_dir: str, umbrella_ec: Set[str], min_spec: float) -> Dict[Tuple[str, str], Dict]:
    """Collect all primer pair candidates from BLAST validation files."""
    candidates = {}
    
    # Find all validation summary files
    pattern = os.path.join(panel_dir, 'results', '**', '*validation*.csv')
    files = glob.glob(pattern, recursive=True)
    
    print(f"Scanning {len(files):,} validation files...", file=sys.stderr)
    
    for filepath in files:
        # Derive source tier from path
        rel_path = os.path.relpath(filepath, panel_dir)
        parts = rel_path.split('/')
        
        if 'full_80pct' in rel_path or 'full_90pct' in rel_path:
            tier = 'tier1'
        elif 'taxonomy_singleton' in rel_path or 'singleton' in rel_path:
            tier = 'tier2'
        elif 'rescue' in rel_path:
            tier = 'tier3'
        elif 'sweep' in rel_path:
            tier = 'sweep'
        else:
            tier = 'tier1'
        
        cluster = next((p for p in parts if p.startswith('cluster_') or p.startswith('combo_')), '')
        
        try:
            with open(filepath, newline='') as fh:
                for row in csv.DictReader(fh):
                    # Extract specificity
                    try:
                        spec = float(row.get('specificity_pct', '0'))
                    except (ValueError, TypeError):
                        continue
                    
                    if spec < min_spec:
                        continue
                    
                    # Extract primer sequences
                    fwd = row.get('forward_seq', '').strip()
                    rev = row.get('reverse_seq', '').strip()
                    
                    if not fwd or not rev:
                        continue
                    
                    # Extract EC hits
                    ec_hits = extract_ec_hits(row.get('shared_subject_ids', ''), umbrella_ec)
                    
                    if not ec_hits:
                        continue
                    
                    key = (fwd, rev)
                    
                    # Keep best specificity for this pair
                    if key not in candidates or spec > candidates[key]['spec']:
                        candidates[key] = {
                            'fwd': fwd,
                            'rev': rev,
                            'spec': spec,
                            'ec_hits': ec_hits,
                            'tier': tier,
                            'cluster': cluster,
                            'pair_id': row.get('pair_id', ''),
                            'on_target': int(float(row.get('on_target_hits', '0') or 0)),
                        }
        except Exception as e:
            # Skip problematic files
            continue
    
    print(f"Found {len(candidates):,} unique primer pairs (≥{min_spec}% specificity)", file=sys.stderr)
    
    return candidates


def greedy_select(candidates: Dict, umbrella_ec: Set[str], top_n: int) -> List[Dict]:
    """Greedy set-cover algorithm to select optimal primer panel."""
    covered = set()
    selected = []
    
    cands_list = list(candidates.values())
    
    for rank in range(1, top_n + 1):
        best = None
        best_new = 0
        best_spec = 0.0
        
        for cand in cands_list:
            if cand.get('picked'):
                continue
            
            new_hits = len(cand['ec_hits'] - covered)
            
            if new_hits <= 0:
                continue
            
            # Select based on: 1) most new coverage, 2) tie-break by specificity
            if new_hits > best_new or (new_hits == best_new and cand['spec'] > best_spec):
                best = cand
                best_new = new_hits
                best_spec = cand['spec']
        
        if best is None:
            print(f"No more primers add new coverage. Stopping at {rank-1} primers.", file=sys.stderr)
            break
        
        best['picked'] = True
        best['rank'] = rank
        best['new_ec'] = best_new
        best['cumulative_ec'] = len(covered) + best_new
        best['cumulative_pct'] = (len(covered) + best_new) / len(umbrella_ec) * 100
        
        covered |= best['ec_hits']
        selected.append(best)
    
    return selected


def main():
    parser = argparse.ArgumentParser(description='EC-based greedy panel selection')
    parser.add_argument('--panel', required=True, help='Panel directory (e.g., iterative_cluster_rhizaria)')
    parser.add_argument('--umbrella', required=True, help='Umbrella FASTA file')
    parser.add_argument('--id-map', required=True, help='EukCensus ID mapping file')
    parser.add_argument('--output', required=True, help='Output CSV file')
    parser.add_argument('--top-n', type=int, default=30, help='Number of primers to select (default: 30)')
    parser.add_argument('--min-spec', type=float, default=80.0, help='Minimum specificity (default: 80)')

    args = parser.parse_args()

    print(f"\n{'='*70}", file=sys.stderr)
    print(f"EC-Based Greedy Panel Selection", file=sys.stderr)
    print(f"{'='*70}", file=sys.stderr)
    print(f"Panel: {args.panel}", file=sys.stderr)
    print(f"Umbrella: {args.umbrella}", file=sys.stderr)
    print(f"Target: Top {args.top_n} primers", file=sys.stderr)
    print(f"Min specificity: {args.min_spec}%", file=sys.stderr)
    print(f"{'='*70}\n", file=sys.stderr)

    # Load target EC IDs
    umbrella_ec = load_umbrella_ec_ids(args.umbrella, args.id_map)

    # Collect candidates
    candidates = collect_candidates(args.panel, umbrella_ec, args.min_spec)

    if not candidates:
        print("ERROR: No valid primer pairs found!", file=sys.stderr)
        sys.exit(1)

    # Greedy selection
    print(f"\nRunning greedy selection...", file=sys.stderr)
    selected = greedy_select(candidates, umbrella_ec, args.top_n)

    # Write output
    os.makedirs(os.path.dirname(args.output), exist_ok=True)

    with open(args.output, 'w', newline='') as fh:
        writer = csv.writer(fh)
        writer.writerow([
            'rank', 'source_tier', 'cluster', 'pair_id',
            'forward_seq', 'reverse_seq',
            'on_target_hits', 'specificity_pct',
            'ec_hits', 'new_ec_added', 'cumulative_ec', 'cumulative_ec_pct'
        ])

        for s in selected:
            writer.writerow([
                s['rank'],
                s['tier'],
                s['cluster'],
                s['pair_id'],
                s['fwd'],
                s['rev'],
                s['on_target'],
                f"{s['spec']:.1f}",
                len(s['ec_hits']),
                s['new_ec'],
                s['cumulative_ec'],
                f"{s['cumulative_pct']:.2f}"
            ])

    # Print summary
    print(f"\n{'='*70}", file=sys.stderr)
    print(f"GREEDY SELECTION RESULTS", file=sys.stderr)
    print(f"{'='*70}", file=sys.stderr)
    print(f"Target EC IDs: {len(umbrella_ec):,}", file=sys.stderr)
    print(f"Primers selected: {len(selected)}", file=sys.stderr)
    if selected:
        print(f"Final coverage: {selected[-1]['cumulative_ec']:,} EC IDs ({selected[-1]['cumulative_pct']:.2f}%)", file=sys.stderr)
        print(f"First primer: {selected[0]['new_ec']:,} EC IDs ({selected[0]['cumulative_pct']:.2f}%)", file=sys.stderr)
    print(f"\nOutput: {args.output}", file=sys.stderr)
    print(f"{'='*70}\n", file=sys.stderr)

    # Print top 10 for preview
    print(f"Top 10 primers:", file=sys.stderr)
    print(f"{'Rank':<6} {'New EC':>8} {'Cumul':>8} {'Cov%':>7} {'Spec':>6} {'Tier':<8}", file=sys.stderr)
    for s in selected[:10]:
        print(f"{s['rank']:<6} {s['new_ec']:>8,} {s['cumulative_ec']:>8,} {s['cumulative_pct']:>6.2f}% {s['spec']:>5.1f}% {s['tier']:<8}", file=sys.stderr)


if __name__ == '__main__':
    main()
