#!/usr/bin/env python3
"""
Conservation-filtered greedy set-cover panel selection.

Creates two filtered greedy panels per taxonomic group:
1. EXCLUDE low conservation (cons_0.2, cons_0.3) - Even with good specificity
2. HIGH conservation only (cons >= 0.5) - Most reliable primers

Usage:
    python3 build_greedy_conservation_filtered.py \
        --panel iterative_cluster_rhizaria \
        --umbrella primer_project/18S_subset/umbrella_output/08_Rhizaria_umbrella.fna \
        --id-map blast_db/eukcensus_id_map.tsv \
        --min-spec 80.0 \
        --min-cons 0.4 \
        --output iterative_cluster_rhizaria/results/greedy_top30_ec_mincons04.csv
"""

import argparse
import csv
import glob
import os
import re
import sys
from collections import defaultdict
from typing import Dict, List, Set, Tuple

csv.field_size_limit(sys.maxsize)


def load_combo_conservation_map(panel_dir: str) -> Dict[str, float]:
    """Load mapping of combo_ID -> conservation value from sweep_manifest.csv."""
    combo_map = {}

    # Find sweep_manifest.csv files
    manifest_pattern = os.path.join(panel_dir, 'results', '**', 'sweep_manifest.csv')
    manifest_files = glob.glob(manifest_pattern, recursive=True)

    for manifest_file in manifest_files:
        try:
            with open(manifest_file) as fh:
                reader = csv.DictReader(fh)
                for row in reader:
                    cluster = row['cluster']
                    combo_id = row['combo_id']
                    conservation = float(row['conservation'])
                    # Store with cluster prefix for full matching
                    key = f"{cluster}/{combo_id}"
                    combo_map[key] = conservation
                    # Also store just combo_id for simpler matching
                    if combo_id not in combo_map:
                        combo_map[combo_id] = conservation
        except Exception as e:
            print(f"Warning: Failed to read {manifest_file}: {e}", file=sys.stderr)
            continue

    return combo_map


def extract_combo_from_path(filepath: str) -> str:
    """Extract combo_ID from file path (e.g., combo_005)."""
    match = re.search(r'(combo_\d+)', filepath)
    if match:
        return match.group(1)
    return None


def load_umbrella_ec_ids(umbrella_fna: str, id_map_file: str) -> Set[str]:
    """Load target EC IDs from umbrella FASTA file."""
    umbrella_orig = set()
    with open(umbrella_fna) as fh:
        for line in fh:
            if line.startswith('>'):
                orig_id = line[1:].split('|')[0].split()[0].strip()
                umbrella_orig.add(orig_id)
    
    orig_to_ec = {}
    with open(id_map_file) as fh:
        for row in csv.DictReader(fh, delimiter='\t'):
            orig = row['original_id']
            ec = row['short_id'].replace('lcl|', '')
            orig_to_ec[orig] = ec
    
    umbrella_ec = {orig_to_ec[o] for o in umbrella_orig if o in orig_to_ec}
    print(f"Loaded {len(umbrella_ec):,} EC IDs from umbrella file", file=sys.stderr)
    return umbrella_ec


def extract_ec_hits(shared_ids_str: str, umbrella_ec: Set[str]) -> Set[str]:
    """Extract EC IDs from shared_subject_ids field."""
    if not shared_ids_str:
        return set()
    
    ec_hits = set()
    for item in shared_ids_str.split(';'):
        item = item.strip()
        if item.startswith('EC') and len(item) >= 9:
            ec_id = item[:9] if item[2:9].isdigit() else item.split('|')[0]
            if ec_id in umbrella_ec:
                ec_hits.add(ec_id)
    return ec_hits


def collect_candidates(panel_dir: str, umbrella_ec: Set[str], min_spec: float,
                      min_cons: float = None, max_cons: float = None) -> Dict[Tuple[str, str], Dict]:
    """
    Collect primer pair candidates with optional conservation filtering.

    Args:
        panel_dir: Path to panel directory
        umbrella_ec: Set of target EC IDs
        min_spec: Minimum BLAST specificity (e.g., 80.0)
        min_cons: Minimum conservation to include (e.g., 0.4 excludes 0.3)
        max_cons: Maximum conservation to include (e.g., 0.5 for high-cons only)
    """
    # Load combo -> conservation mapping
    combo_map = load_combo_conservation_map(panel_dir)
    print(f"Loaded conservation mapping for {len(combo_map)} combo IDs", file=sys.stderr)

    candidates = {}
    pattern = os.path.join(panel_dir, 'results', '**', '*validation*.csv')
    files = glob.glob(pattern, recursive=True)

    files_passed = 0
    files_rejected = 0
    primers_rejected_by_cons = 0

    print(f"Scanning {len(files):,} validation files...", file=sys.stderr)
    if min_cons is not None:
        print(f"  Conservation filter: >= {min_cons}", file=sys.stderr)
    if max_cons is not None:
        print(f"  Conservation filter: <= {max_cons}", file=sys.stderr)

    for filepath in files:
        # Extract combo_ID from path and look up conservation
        combo_id = extract_combo_from_path(filepath)
        cons = combo_map.get(combo_id) if combo_id else None

        # Apply conservation filters
        if cons is not None:
            if min_cons is not None and cons < min_cons:
                files_rejected += 1
                continue
            if max_cons is not None and cons > max_cons:
                files_rejected += 1
                continue
        
        files_passed += 1
        
        try:
            with open(filepath) as fh:
                for row in csv.DictReader(fh):
                    spec_str = row.get('specificity_pct', '0')
                    try:
                        spec = float(spec_str)
                    except:
                        continue
                    
                    if spec < min_spec:
                        continue
                    
                    pair_id = row['pair_id']
                    fwd = row['forward_seq']
                    rev = row['reverse_seq']
                    shared = row.get('shared_subject_ids', '')
                    
                    ec_hits = extract_ec_hits(shared, umbrella_ec)
                    if not ec_hits:
                        continue
                    
                    key = (fwd, rev)
                    if key not in candidates or spec > candidates[key]['specificity']:
                        candidates[key] = {
                            'pair_id': pair_id,
                            'specificity': spec,
                            'ec_coverage': ec_hits,
                            'filepath': filepath,
                            'conservation': cons
                        }
        except Exception as e:
            print(f"Warning: Failed to read {filepath}: {e}", file=sys.stderr)
            continue
    
    print(f"Found {len(candidates):,} unique primer pairs (≥{min_spec}% specificity)", file=sys.stderr)
    print(f"  Files passed conservation filter: {files_passed}", file=sys.stderr)
    print(f"  Files rejected by filter: {files_rejected}", file=sys.stderr)
    return candidates


def greedy_set_cover(candidates: Dict, umbrella_ec: Set[str], top_n: int) -> List[Dict]:
    """Perform greedy set-cover selection."""
    selected = []
    covered = set()
    remaining_candidates = dict(candidates)

    for rank in range(1, top_n + 1):
        if not remaining_candidates:
            print(f"No more candidates available. Stopping at {rank-1} primers.", file=sys.stderr)
            break

        # Find primer pair covering most new sequences
        best_pair = None
        best_key = None
        max_new_coverage = 0

        for key, info in remaining_candidates.items():
            new_coverage = info['ec_coverage'] - covered
            new_count = len(new_coverage)

            if new_count > max_new_coverage:
                max_new_coverage = new_count
                best_pair = info
                best_key = key
            elif new_count == max_new_coverage and best_pair is not None:
                # Tie-breaker: higher specificity wins
                if info['specificity'] > best_pair['specificity']:
                    best_pair = info
                    best_key = key

        if max_new_coverage == 0:
            print(f"No more primers add new coverage. Stopping at {rank-1} primers.", file=sys.stderr)
            break

        # Add to selection
        covered.update(best_pair['ec_coverage'])
        selected.append({
            'rank': rank,
            'pair_id': best_pair['pair_id'],
            'forward_seq': best_key[0],
            'reverse_seq': best_key[1],
            'specificity_pct': best_pair['specificity'],
            'conservation': best_pair['conservation'] if best_pair['conservation'] is not None else 'NA',
            'new_ec_added': max_new_coverage,
            'cumulative_ec': len(covered),
            'cumulative_ec_pct': 100.0 * len(covered) / len(umbrella_ec)
        })

        del remaining_candidates[best_key]

    print(f"Primers selected: {len(selected)}", file=sys.stderr)
    print(f"Final coverage: {len(covered):,} EC IDs ({100.0 * len(covered) / len(umbrella_ec):.2f}%)", file=sys.stderr)
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--panel', required=True, help='Panel directory (e.g., iterative_cluster_rhizaria)')
    parser.add_argument('--umbrella', required=True, help='Umbrella FASTA file')
    parser.add_argument('--id-map', required=True, help='EukCensus ID map TSV')
    parser.add_argument('--output', required=True, help='Output CSV file')
    parser.add_argument('--top-n', type=int, default=30, help='Number of primers to select (default: 30)')
    parser.add_argument('--min-spec', type=float, default=80.0, help='Minimum BLAST specificity (default: 80.0)')
    parser.add_argument('--min-cons', type=float, default=None, help='Minimum conservation (e.g., 0.4 to exclude 0.2, 0.3)')
    parser.add_argument('--max-cons', type=float, default=None, help='Maximum conservation (e.g., 0.5 for high-cons only)')

    args = parser.parse_args()

    # Load target sequences
    umbrella_ec = load_umbrella_ec_ids(args.umbrella, args.id_map)

    # Collect candidates with conservation filtering
    candidates = collect_candidates(args.panel, umbrella_ec, args.min_spec, args.min_cons, args.max_cons)

    if not candidates:
        print("ERROR: No candidates found!", file=sys.stderr)
        sys.exit(1)

    # Perform greedy selection
    selected = greedy_set_cover(candidates, umbrella_ec, args.top_n)

    # Write output
    with open(args.output, 'w', newline='') as fh:
        fieldnames = ['rank', 'pair_id', 'forward_seq', 'reverse_seq', 'specificity_pct',
                     'conservation', 'new_ec_added', 'cumulative_ec', 'cumulative_ec_pct']
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(selected)

    print(f"Output: {args.output}", file=sys.stderr)


if __name__ == '__main__':
    main()

