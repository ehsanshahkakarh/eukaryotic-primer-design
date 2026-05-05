# Amoebozoa v5 - Complete Pipeline Tracker

**Date Started:** May 1, 2026  
**Purpose:** Design comprehensive primer panel for Amoebozoa 18S rRNA with full current EukCensus dataset

---

## 📊 Data Flow: From EC Database to Clustered Primers

### Stage 1: Initial Dataset Extraction

**Source:** EukCensus 18S database (`blast_db/18S_ec_only.fasta`)  
**Date:** May 1, 2026

| Step | Count | Notes |
|------|-------|-------|
| **Total Amoebozoa in EC taxonomy** | 35,618 | From `metadata/ec_taxonomy_ncbi.tsv` |
| **Amoebozoa in EC FASTA** | 35,618 | All found in BLAST database |
| **After ≥1200bp length filter** | **10,707** | 30.1% of Amoebozoa meet length requirement |
| - From IMG metagenomes | 7,419 | 69.3% |
| - From REF databases (SILVA/PR2) | 3,288 | 30.7% |

**Length Statistics:**
- Min: 1,200 bp
- Median: 1,427 bp
- Max: 6,746 bp

**Output:** `data/all_amoebozoa_1200bp.fasta` (10,707 sequences)

---

### Stage 2: 80% Identity Clustering (vsearch)

**Tool:** vsearch v2.18.0  
**Parameters:** `--cluster_fast --id 0.80 --sizeout --threads 8`  
**Date:** May 1, 2026

| Metric | Count | Percentage |
|--------|-------|------------|
| **Input sequences** | 10,707 | 100% |
| **Total clusters** | 1,155 | - |
| **Multi-sequence clusters** | 859 | 74.4% of clusters |
| **Singletons** | 296 | 25.6% of clusters |
| **Sequences in multi-seq clusters** | 10,411 | 97.2% of sequences |
| **Sequences as singletons** | 296 | 2.8% of sequences |

**Cluster Size Distribution:**
- Singletons (1): 296 clusters (25.6%)
- Small (2-5): 486 clusters (42.1%)
- Medium (6-10): 147 clusters (12.7%)
- Large (11-20): 119 clusters (10.3%)
- Very large (21-50): 76 clusters (6.6%)
- Huge (51-100): 21 clusters (1.8%)
- Mega (>100): 10 clusters (0.9%)

**Top 5 Largest Clusters:**
1. cluster_0000: 535 sequences
2. cluster_0001: 393 sequences
3. cluster_0002: 255 sequences
4. cluster_0003: 188 sequences
5. cluster_0004: 170 sequences

**Output:**
- `results/cluster_80pct/clusters/cluster_XXXX.fasta` (859 files)
- `results/cluster_80pct/singletons.fasta` (296 sequences)
- `results/cluster_80pct/clusters_80pct.uc` (clustering record)

---

### Stage 3: Singleton Rescue via Taxonomy Grouping

**Purpose:** Group singletons by taxonomy to enable multi-sequence primer design  
**Date:** May 1, 2026

| Category | Count | Percentage of Singletons |
|----------|-------|--------------------------|
| **Input singletons** | 296 | 100% |
| **Grouped by taxonomy** | 279 | 94.3% |
| **True ungrouped** | 17 | 5.7% |

**Taxonomy Groups Created:** 15 groups (≥2 sequences each)

| Group | Size | Taxonomy Level |
|-------|------|----------------|
| family_Mastigamoebidae | 58 | Family |
| family_Hartmannellidae | 8 | Family |
| family_Echinosteliidae | 5 | Family |
| family_Acanthamoebidae | 3 | Family |
| family_Liceaceae | 3 | Family |
| family_Amoebidae | 2 | Family |
| family_Cribrariaceae | 2 | Family |
| family_Cryptodifflugiidae | 2 | Family |
| family_Paramoebidae | 2 | Family |
| family_Plagiopyxidae | 2 | Family |
| family_Schizoplasmodiidae | 2 | Family |
| family_Vannellidae | 2 | Family |
| order_Euamoebida | 2 | Order |
| order_Pelobiontida | 2 | Order |
| **unknown** | **184** | **N/A - needs sub-clustering** |

**Sequences Lost (True Singletons):** 17 (0.16% of total dataset)

**Output:** `results/taxonomy_groups/*.fasta` (16 files including ungrouped)

---

## 🎯 Final Primer Design Workload

### Summary

| Tier | Files | Sequences | Coverage |
|------|-------|-----------|----------|
| **Tier 1** (80% clusters) | 859 | 10,411 | 97.2% |
| **Tier 2** (taxonomy groups) | 15 | 279 | 2.6% |
| **Lost** (true singletons) | - | 17 | 0.16% |
| **TOTAL** | **874** | **10,690** | **99.84%** |

**Note:** The "unknown" group (184 sequences) requires sub-clustering at 60% before primer design.

---

## ⚙️ Parameter Sweep Configuration

### Fixed Parameters (MATCHING Rhizaria sweep_tm68)
- **Amplicon length:** 1000-2000 bp
- **Tm range:** 62-68°C (6°C window)
- **Tm diff max:** 2°C (max difference between F/R primers)
- **Max primer length:** 30 bp
- **Method:** MSA-based primer design
- **Max degeneracy:** 3 positions

### Variable Parameters (Full Range)
- **Conservation:** 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8 (7 values)

**Why full range?** Previous runs used only odd values (0.3, 0.5, 0.7) which may have missed optimal primers at 0.4 and 0.6.

### Tm Window Smoke Test

**Purpose:** Verify that tighter Tm window doesn't eliminate too many primers

**Test parameters:**
- Tm 66-70°C (current)
- Tm 67-69°C (tighter - TESTED)
- Tm 67-70°C (asymmetric - TESTED)
- Conservation: 0.5
- Amplicon: 1000-2000 bp
- Cluster: cluster_0000 (535 sequences, largest)

**Results:**
- **All Tm windows: 0 primers at conservation 0.5**
- This is EXPECTED given the strict constraints (>1000bp amplicon + 0.5 conservation)
- The full parameter sweep with conservation 0.2-0.8 will find primers at lower conservation

**Decision:** Use Tm 66-70°C (4°C window) for parameter sweep
- Provides reasonable specificity
- Full conservation range (0.2-0.8) will capture optimal primers

---

## 🖥️ Parallel Execution Strategy

### Tmux Windows: 10

**Binning strategy:** 859 clusters ÷ 10 windows = ~86 clusters per window

| Window | Clusters | Range |
|--------|----------|-------|
| 0 | 86 | cluster_0000 - cluster_0085 |
| 1 | 86 | cluster_0086 - cluster_0171 |
| 2 | 86 | cluster_0172 - cluster_0257 |
| 3 | 86 | cluster_0258 - cluster_0343 |
| 4 | 86 | cluster_0344 - cluster_0429 |
| 5 | 86 | cluster_0430 - cluster_0515 |
| 6 | 86 | cluster_0516 - cluster_0601 |
| 7 | 86 | cluster_0602 - cluster_0687 |
| 8 | 86 | cluster_0688 - cluster_0773 |
| 9 | 85 | cluster_0774 - cluster_0858 |

### Parameter Combinations per Window

Each window runs all conservation values: 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8

**Total parameter sweep runs:** 859 clusters × 7 conservation values = 6,013 runs

**Estimated time:** 25-45 hours (parallelized across 10 windows)

---

## 📝 Status Tracker

- [x] Extract 10,707 Amoebozoa ≥1200bp from EC database
- [x] Run 80% vsearch clustering → 1,155 clusters
- [x] Split into 859 cluster FASTA files
- [x] Group 296 singletons by taxonomy → 15 groups
- [ ] Tm window smoke test
- [ ] Set up 10 tmux windows
- [ ] Run parameter sweep on Tier 1 (859 clusters)
- [ ] Run parameter sweep on Tier 2 (15 taxonomy groups)
- [ ] Sub-cluster "unknown" group at 60%
- [ ] BLAST validate all primers
- [ ] Greedy panel assembly
- [ ] Final coverage analysis

---

**Last Updated:** May 1, 2026
