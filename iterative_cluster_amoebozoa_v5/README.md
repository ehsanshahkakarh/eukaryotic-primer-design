# Amoebozoa v5 - Full Dataset Primer Design

## Overview

**Version 5** uses the **complete current EukCensus Amoebozoa dataset** (10,707 sequences ≥1200bp) compared to v4 which only used 3,213 sequences (~30% of available data).

## Why v5?

During EC validation of v4, we discovered that the v4 input file (`all_amoebozoa_1200bp.fasta` with 3,213 sequences) was created from an older or filtered version of the EukCensus database. The current EC database contains **10,707 Amoebozoa sequences ≥1200bp**, meaning v4 was missing ~7,500 sequences (+233% increase).

### Root Cause of v4's Incomplete Dataset

The v4 input file was likely:
1. Extracted from an earlier version of EukCensus before recent updates
2. Filtered by metadata (e.g., sample prevalence, abundance thresholds)
3. Created: April 5, 2026 03:17 (possibly before database expansion)

## Dataset Comparison

| Metric | v4 | v5 | Change |
|--------|----|----|--------|
| **Input sequences** | 3,213 | 10,707 | +7,494 (+233%) |
| **Total clusters (80%)** | 1,075 | 1,155 | +80 (+7%) |
| **Multi-seq clusters** | 532 | 859 | +327 (+61%) |
| **Singletons** | 543 | 296 | -247 (-45%) |
| **Avg cluster size** | 3.0 | 9.3 | +6.3 (+210%) |

### Key Insights

1. **3x more input data** but only **7% more clusters** - clustering is effective at grouping the expanded dataset
2. **Larger clusters** - average size went from 3.0 to 9.3, meaning each cluster represents more diversity
3. **Fewer singletons** - dropped from 543 to 296 because new sequences joined existing clusters
4. **61% more multi-sequence clusters** - this is the primer design workload (859 MSA/primer runs vs 532)

## 80% Clustering Results

```
Total sequences:  10,707
Total clusters:   1,155
Avg cluster size: 9.3

Cluster Size Distribution:
  Singletons (1):    296 clusters (25.6%)
  Small (2-5):       486 clusters (42.1%)
  Medium (6-10):     147 clusters (12.7%)
  Large (11-20):     119 clusters (10.3%)
  Very large (21-50): 76 clusters (6.6%)
  Huge (51-100):      21 clusters (1.8%)
  Mega (>100):        10 clusters (0.9%)

Top 5 Largest Clusters:
  #1: 535 sequences
  #2: 393 sequences
  #3: 255 sequences
  #4: 188 sequences
  #5: 170 sequences
```

## Sequence Sources

- **IMG (metagenomes):** 7,419 (69.3%)
- **REF (databases):** 3,288 (30.7%)

The additional 7,494 sequences in v5 vs v4 break down as:
- IMG: +5,100 sequences
- REF: +2,394 sequences

## Expected Workload

**859 multi-sequence clusters** will require:
1. Multiple sequence alignment (MAFFT)
2. Primer design (ppdesign)
3. BLAST validation against EC database

At ~2-3 minutes per cluster, this is approximately **25-45 hours of compute time** for the full pipeline.

## Directory Structure

```
iterative_cluster_amoebozoa_v5/
├── data/
│   └── all_amoebozoa_1200bp.fasta      # 10,707 sequences
├── results/
│   └── cluster_80pct/
│       ├── clusters_80pct.uc           # vsearch clustering output
│       ├── centroids_80pct.fasta       # cluster centroids
│       └── logs/
│           └── clustering_80pct.log    # vsearch log
├── src/
│   └── split_clusters.py               # Split UC into per-cluster FASTAs
├── analyze_clustering.py               # Clustering analysis script
└── README.md
```

## Next Steps

1. **Split clusters** - Use `split_clusters.py` to create per-cluster FASTA files
2. **Run tier 1 primer design** - MSA + ppdesign for 859 multi-sequence clusters
3. **BLAST validation** - Validate primers against EC database (401k sequences)
4. **Taxonomy-guided rescue** - Handle the 296 singletons
5. **Panel assembly** - Greedy set-cover to select optimal primer panel

## Extraction Details

- **Extraction date:** May 1, 2026
- **EC taxonomy version:** `metadata/ec_taxonomy_ncbi.tsv` (35,618 Amoebozoa entries)
- **EC FASTA:** `blast_db/18S_ec_only.fasta` (401,344 total sequences)
- **Length filter:** ≥1,200 bp
- **ID mapping:** Original IDs preserved (IMG_xxx, REF_xxx format)

## Quality Metrics

- **Median sequence length:** 1,427 bp
- **Length range:** 1,200 - 6,746 bp
- **Clustering identity:** 80%
- **Clustering tool:** vsearch v2.18.0

---

**Created:** May 1, 2026  
**Status:** Clustering complete, ready for primer design 
