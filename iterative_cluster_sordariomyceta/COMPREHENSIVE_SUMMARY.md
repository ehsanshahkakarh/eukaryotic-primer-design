# Iterative Cluster Sordariomyceta - Comprehensive Summary

**Generated:** May 04, 2026 at 01:53
**Project Path:** `/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data/iterative_cluster_sordariomyceta`

---

## 📊 Overview

**Taxonomic Clade:** Sordariomycetes (Fungi, Ascomycota)

### Quick Stats

| Metric | Value |
|--------|-------|
| **Total Input Sequences** | 5,758 |
| **IMG Sequences (Metagenomes)** | 1,072 (18.6%) |
| **REF Sequences (Databases)** | 4,686 (81.4%) |
| **80% Clustering Total Clusters** | 0 |
| **Multi-sequence Clusters** | N/A |
| **Singleton Clusters** | N/A |
| **Largest Cluster Size** | N/A |
| **Reclustered Oversized Clusters** | No |

---

## 🧬 Data Source: EukCensus Database

### Input Dataset

- **Source File:** `all_sordariomyceta_1200bp.fasta`
- **Total Sequences:** 5,758 sequences ≥1,200 bp
- **Extraction Date:** April 20, 2026

### Source Breakdown

**IMG/M Metagenome MAGs:**
- Count: 1,072 sequences
- Percentage: 18.6% of total dataset
- Source: JGI IMG/M database (environmental metagenomes)

**Reference Database Sequences:**
- Count: 4,686 sequences
- Percentage: 81.4% of total dataset
- Sources: SILVA, PR2, GenBank

---

## 🔬 Clustering Analysis

### 80% Identity Clustering (Tier 1)

**Clustering Tool:** vsearch v2.18.0
**Identity Threshold:** 80%
**Method:** `--cluster_fast`

**Results:**
- Total clusters: 0
- Multi-sequence clusters: N/A (0.0%)
- Singleton clusters: N/A (0.0%)
- Average cluster size: 0.0
- Largest cluster: N/A sequences




---

## 🧪 Primer Design

### Parameters

**Amplicon Length:** 1,000-2,000 bp (long amplicons for comprehensive coverage)
**Tm Range:** 62-68°C (6°C window)
**Tm Difference (F/R):** ≤2°C
**Max Degeneracy:** 3 positions
**Conservation Range:** 0.2-0.8 (7 values tested)
**Method:** MSA-based design

### Results

**Total Primer Pairs Generated:** 0
**Clusters with Primers:** 325

---

## ✅ BLAST Validation (EukCensus Database)

**Validation Performed:** Yes


**Database:** EukCensus 18S (401,344 sequences)
**Validation Threshold:** ≥95% specificity for target clade

### Summary Statistics

| Metric | Value |
|--------|-------|
| **Primer Pairs Validated** | 0 |
| **Mean Specificity** | 0.0% |
| **High Specificity (≥95%)** | 0 pairs |

**Log File:** `ec_blast_validation_batch.log`


---

## 📁 Directory Structure

```
iterative_cluster_sordariomyceta/
├── data/                      # Input sequences
│   └── *.fasta               # 5,758 sequences
├── results/
│   ├── cluster_80pct/        # 80% clustering results
│   │   ├── clusters/         # Per-cluster FASTA files
│   │   ├── *.uc              # vsearch output
│   │   └── centroids*.fasta  # Cluster representatives

│   ├── parameter_sweep/      # Primer design results
│   │   ├── alignments/       # MAFFT alignments
│   │   └── cons_*/           # Results per conservation value
│   └── blast_validation/     # EC validation results
└── ec_blast_validation_batch.log

```

---

## 📈 Coverage Metrics


*Coverage analysis pending final panel assembly*

Expected metrics:
- Percentage of EukCensus sequences covered
- Percentage of IMG MAGs covered
- Taxonomic breadth (families/genera covered)


---

## ⏱️ Runtime Estimates


**Typical Pipeline Stages:**

| Stage | Est. Time | Notes |
|-------|-----------|-------|
| Clustering (80%) | ~10-30 min | vsearch on all input seqs |
| Reclustering (90-97%) | ~5-15 min | If needed for oversized clusters |
| MSA (MAFFT) | ~1-3 min/cluster | Depends on cluster size |
| Primer Design | ~2-5 min/cluster | Per conservation value |
| Full Parameter Sweep | ~24-48 hrs | Parallelized across tmux windows |
| BLAST Validation | ~10-30 min/cluster | Against EC database |

*Actual times vary based on dataset size and parallelization*


---

**Last Updated:** May 04, 2026
