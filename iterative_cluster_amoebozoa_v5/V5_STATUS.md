# Amoebozoa v5 - Complete Status Report

**Date:** May 1, 2026  
**Status:** ✅ **READY FOR PRIMER DESIGN**  
**Location:** `/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data/iterative_cluster_amoebozoa_v5`

---

## ✅ Completed Setup Tasks

- [x] Extracted full 10,707 Amoebozoa sequences ≥1200bp from current EC database
- [x] Created independent v5 directory structure (no symlinks to v4)
- [x] Ran 80% vsearch clustering → 1,155 clusters
- [x] Split into 859 individual cluster FASTA files
- [x] Created singletons FASTA with 296 sequences
- [x] Verified data integrity (10,707 total sequences accounted for)

---

## 📊 Dataset Summary

### Input Data
| Metric | Value |
|--------|-------|
| **Total sequences** | 10,707 |
| **IMG (metagenomes)** | 7,419 (69.3%) |
| **REF (databases)** | 3,288 (30.7%) |
| **Length range** | 1,200 - 6,746 bp |
| **Median length** | 1,427 bp |
| **Extraction date** | May 1, 2026 |

### Clustering Results (80% identity)
| Metric | Value |
|--------|-------|
| **Total clusters** | 1,155 |
| **Multi-sequence clusters** | 859 (74.4%) |
| **Singletons** | 296 (25.6%) |
| **Average cluster size** | 9.3 sequences |
| **Largest cluster** | 535 sequences (cluster_0000) |
| **Smallest multi-seq** | 2 sequences |

### Top 10 Largest Clusters
```
cluster_0000: 535 sequences
cluster_0001: 393 sequences
cluster_0002: 255 sequences
cluster_0003: 188 sequences
cluster_0004: 170 sequences
cluster_0005: 139 sequences
cluster_0006: 127 sequences
cluster_0007: 117 sequences
cluster_0008: 114 sequences
cluster_0009: 114 sequences
```

---

## 📁 Directory Structure

```
iterative_cluster_amoebozoa_v5/
├── data/
│   └── all_amoebozoa_1200bp.fasta          # 10,707 sequences
├── results/
│   ├── cluster_80pct/                      # TIER 1
│   │   ├── clusters/                        # 859 cluster FASTA files
│   │   │   ├── cluster_0000.fasta          # (535 seqs)
│   │   │   ├── cluster_0001.fasta          # (393 seqs)
│   │   │   ├── ...
│   │   │   └── cluster_0858.fasta          # (2+ seqs)
│   │   ├── singletons.fasta                 # 296 singleton sequences (used for Tier 2)
│   │   ├── centroids_80pct.fasta           # Cluster centroids
│   │   ├── clusters_80pct.uc               # vsearch clustering output
│   │   └── logs/
│   │       └── clustering_80pct.log
│   └── taxonomy_groups/                    # TIER 2
│       ├── family_Mastigamoebidae.fasta    # (58 seqs)
│       ├── family_Hartmannellidae.fasta    # (8 seqs)
│       ├── unknown.fasta                    # (184 seqs) - needs sub-clustering
│       ├── ungrouped_singletons.fasta      # (17 seqs) - true orphans
│       └── ... (12 more taxonomy groups)
├── src/
│   ├── split_clusters.py                   # Cluster splitting script
│   └── group_singletons_by_taxonomy.py     # Singleton grouping script
├── analyze_clustering.py                   # Analysis script
├── README.md                               # Overview documentation
├── V5_STATUS.md                            # This file
└── SINGLETON_RESCUE_SUMMARY.md             # Tier 2 strategy
```

**Disk usage:** 39 MB total

---

## 🔍 v4 vs v5 Comparison

| Metric | v4 | v5 | Change |
|--------|----|----|--------|
| **Input sequences** | 3,213 | 10,707 | **+7,494 (+233%)** |
| **Total clusters** | 1,075 | 1,155 | +80 (+7%) |
| **Multi-seq clusters** | 532 | 859 | **+327 (+61%)** |
| **Singletons** | 543 | 296 | -247 (-45%) |
| **Avg cluster size** | 3.0 | 9.3 | +6.3 (+210%) |

### Key Insights
- **3.3x more input data** but only **7% more clusters** → clustering efficiently grouped the new sequences
- **Larger, more diverse clusters** → better coverage per primer pair
- **Fewer singletons** → new sequences mostly joined existing clusters
- **61% more primer design workload** → 859 vs 532 multi-sequence clusters

---

## 🎯 Next Steps: Primer Design Pipeline

### Tier 1: Multi-Sequence Clusters (859 clusters)

**Location:** `results/cluster_80pct/clusters/`

For each of the 859 cluster FASTA files:

1. **Multiple Sequence Alignment (MAFFT)**
   ```bash
   mafft --auto cluster_XXXX.fasta > cluster_XXXX.aln.fasta
   ```

2. **Primer Design (ppdesign)**
   - Target parameters: tight Tm window, >1000bp amplicon
   - Conservation threshold: 0.4-0.7 (adjust as needed)
   - Max degeneracy: 3 positions

3. **BLAST Validation**
   - Validate against EC database (401k sequences)
   - Threshold: ≥80% specificity for Amoebozoa

### Tier 2: Taxonomy-Grouped Singletons (16 groups, 296 sequences)

**Location:** `results/taxonomy_groups/`

✅ **Singletons have been grouped by taxonomy** (family/order level)

**Breakdown:**
- 15 taxonomy groups (2-58 sequences each)
- 184 sequences with unknown taxonomy (needs special handling)
- 17 true ungrouped singletons

**Top groups:**
- `family_Mastigamoebidae.fasta` - 58 sequences
- `family_Hartmannellidae.fasta` - 8 sequences
- `family_Echinosteliidae.fasta` - 5 sequences
- `unknown.fasta` - 184 sequences (consider sub-clustering at 60%)

**Primer design:** Same pipeline as Tier 1, run on each taxonomy group

See `SINGLETON_RESCUE_SUMMARY.md` for detailed strategy.

### Expected Runtime
- **Per cluster:** ~2-3 minutes (MSA + primer design + BLAST)
- **Total Tier 1:** 25-45 hours for 859 clusters
- **Total Tier 2:** 1-2 hours for 16 groups
- **Parallelization:** Can run multiple clusters simultaneously

---

## ✅ Verification Checklist

- [x] No symlinks to v4 (completely independent)
- [x] All 10,707 sequences accounted for (10,411 in clusters + 296 singletons)
- [x] 859 cluster FASTA files created
- [x] Singletons file created
- [x] Clustering parameters documented
- [x] Ready for primer design

---

## 🔧 Scripts and Tools

### Available Scripts
- `extract_amoebozoa_full_1200bp.py` - Data extraction (completed)
- `src/split_clusters.py` - Cluster splitting (completed)
- `analyze_clustering.py` - Clustering analysis (completed)

### Required Tools for Next Steps
- MAFFT (alignment)
- ppdesign (primer design)
- BLAST+ (validation)
- vsearch v2.18.0 (already used)

---

**Last updated:** May 1, 2026  
**Ready for:** Tier 1 primer design on 859 multi-sequence clusters
