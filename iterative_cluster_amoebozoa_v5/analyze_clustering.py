#!/usr/bin/env python3
"""Analyze 80% clustering results for v5 and compare with v4."""

import csv
from collections import defaultdict, Counter
from pathlib import Path

UC_FILE = Path("results/cluster_80pct/clusters_80pct.uc")
CENTROIDS_FILE = Path("results/cluster_80pct/centroids_80pct.fasta")

def parse_uc_file(uc_path):
    """Parse vsearch UC file and return cluster statistics."""
    clusters = defaultdict(list)
    centroid_map = {}
    
    with open(uc_path) as f:
        for line in f:
            if line.startswith('#'):
                continue
            parts = line.strip().split('\t')
            if len(parts) < 9:
                continue
            
            rec_type = parts[0]
            cluster_id = parts[1]
            seq_id = parts[8]
            
            if rec_type == 'S':  # Centroid (singleton)
                clusters[cluster_id].append(seq_id)
                centroid_map[cluster_id] = seq_id
            elif rec_type == 'H':  # Hit (cluster member)
                target = parts[9]
                clusters[cluster_id].append(seq_id)
                if cluster_id not in centroid_map:
                    centroid_map[cluster_id] = target
            elif rec_type == 'C':  # Cluster summary
                pass  # We already have the info from S/H records
    
    return clusters, centroid_map

def count_source_types(seq_ids):
    """Count IMG vs REF sequences."""
    img = sum(1 for sid in seq_ids if sid.startswith('IMG_'))
    ref = sum(1 for sid in seq_ids if sid.startswith('REF_'))
    other = len(seq_ids) - img - ref
    return {'IMG': img, 'REF': ref, 'other': other}

def analyze_clusters(clusters):
    """Analyze cluster size distribution."""
    sizes = [len(members) for members in clusters.values()]
    sizes.sort(reverse=True)
    
    size_dist = Counter()
    for size in sizes:
        if size == 1:
            size_dist['1 (singleton)'] += 1
        elif size <= 5:
            size_dist['2-5'] += 1
        elif size <= 10:
            size_dist['6-10'] += 1
        elif size <= 20:
            size_dist['11-20'] += 1
        elif size <= 50:
            size_dist['21-50'] += 1
        elif size <= 100:
            size_dist['51-100'] += 1
        else:
            size_dist['>100'] += 1
    
    return sizes, size_dist

def main():
    print("="*70)
    print("Amoebozoa v5 - 80% Clustering Analysis")
    print("="*70)
    
    # Parse clustering
    clusters, centroid_map = parse_uc_file(UC_FILE)
    
    # Basic statistics
    total_seqs = sum(len(members) for members in clusters.values())
    num_clusters = len(clusters)
    
    print(f"\n📊 Basic Statistics:")
    print(f"  Total sequences:  {total_seqs:,}")
    print(f"  Total clusters:   {num_clusters:,}")
    print(f"  Avg cluster size: {total_seqs / num_clusters:.1f}")
    
    # Cluster size distribution
    sizes, size_dist = analyze_clusters(clusters)
    
    print(f"\n📈 Cluster Size Distribution:")
    for category in ['1 (singleton)', '2-5', '6-10', '11-20', '21-50', '51-100', '>100']:
        if category in size_dist:
            count = size_dist[category]
            pct = count / num_clusters * 100
            print(f"  {category:15s}: {count:4d} clusters ({pct:5.1f}%)")
    
    print(f"\n🔝 Top 20 Largest Clusters:")
    for i, size in enumerate(sizes[:20], 1):
        print(f"  #{i:2d}: {size:4d} sequences")
    
    # Source breakdown
    all_seqs = [sid for members in clusters.values() for sid in members]
    sources = count_source_types(all_seqs)
    
    print(f"\n🧬 Sequence Sources:")
    print(f"  IMG (metagenomes): {sources['IMG']:,} ({sources['IMG']/total_seqs*100:.1f}%)")
    print(f"  REF (databases):   {sources['REF']:,} ({sources['REF']/total_seqs*100:.1f}%)")
    if sources['other'] > 0:
        print(f"  Other:             {sources['other']:,}")
    
    # Multi-sequence vs singleton breakdown
    multi_seq = sum(1 for size in sizes if size > 1)
    singletons = sum(1 for size in sizes if size == 1)
    
    print(f"\n🎯 Cluster Types:")
    print(f"  Multi-sequence:  {multi_seq:,} clusters ({multi_seq/num_clusters*100:.1f}%)")
    print(f"  Singletons:      {singletons:,} clusters ({singletons/num_clusters*100:.1f}%)")
    
    # Comparison with v4
    print(f"\n📊 Comparison with v4:")
    print(f"  {'Metric':<25s} {'v4':>12s} {'v5':>12s} {'Change':>12s}")
    print(f"  {'-'*25} {'-'*12} {'-'*12} {'-'*12}")
    
    v4_seqs = 3213
    v4_clusters = 532  # multi-seq clusters from v4
    v4_singletons = 543
    v4_total_clusters = v4_clusters + v4_singletons
    
    print(f"  {'Input sequences':<25s} {v4_seqs:>12,} {total_seqs:>12,} {total_seqs-v4_seqs:>+12,}")
    print(f"  {'Total clusters':<25s} {v4_total_clusters:>12,} {num_clusters:>12,} {num_clusters-v4_total_clusters:>+12,}")
    print(f"  {'Multi-seq clusters':<25s} {v4_clusters:>12,} {multi_seq:>12,} {multi_seq-v4_clusters:>+12,}")
    print(f"  {'Singletons':<25s} {v4_singletons:>12,} {singletons:>12,} {singletons-v4_singletons:>+12,}")
    
    # Expected primer design workload
    print(f"\n🎯 Expected Primer Design Workload:")
    print(f"  Multi-sequence clusters requiring primer design: {multi_seq:,}")
    print(f"  (This is the number of MSAs and primer design runs needed)")
    
    print("\n" + "="*70)

if __name__ == '__main__':
    main()
