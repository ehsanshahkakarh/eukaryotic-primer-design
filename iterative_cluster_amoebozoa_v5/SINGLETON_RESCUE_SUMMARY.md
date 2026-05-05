# Singleton Rescue Strategy - Tier 2

## Overview

After 80% clustering, we have **296 singleton sequences** that didn't group with any other sequences. To maximize primer coverage, we attempt to rescue these by grouping them based on taxonomy.

## Taxonomy-Based Grouping Results

### Summary Statistics

| Category | Count |
|----------|-------|
| **Input singletons** | 296 |
| **Taxonomy groups created** | 15 |
| **Sequences grouped by taxonomy** | 279 (94.3%) |
| **True ungrouped singletons** | 17 (5.7%) |

### Taxonomy Groups (≥2 sequences)

| Group | Size | File |
|-------|------|------|
| **Unknown taxonomy** | 184 | `unknown.fasta` |
| Mastigamoebidae | 58 | `family_Mastigamoebidae.fasta` |
| Hartmannellidae | 8 | `family_Hartmannellidae.fasta` |
| Echinosteliidae | 5 | `family_Echinosteliidae.fasta` |
| Acanthamoebidae | 3 | `family_Acanthamoebidae.fasta` |
| Liceaceae | 3 | `family_Liceaceae.fasta` |
| Amoebidae | 2 | `family_Amoebidae.fasta` |
| Cribrariaceae | 2 | `family_Cribrariaceae.fasta` |
| Cryptodifflugiidae | 2 | `family_Cryptodifflugiidae.fasta` |
| Paramoebidae | 2 | `family_Paramoebidae.fasta` |
| ...and 5 more | 10 | Various |

## The "Unknown" Group Challenge

**184 sequences (62% of singletons)** have no detailed taxonomy beyond "Amoebozoa". These are primarily:
- IMG metagenome sequences from environmental samples
- No family/genus/species annotation in EukCensus
- Potentially novel or uncultured lineages

### Options for the Unknown Group

1. **Option A: Design primers anyway** (recommended)
   - Run MSA on all 184 sequences together
   - If alignment quality is poor, split into sub-groups by sequence similarity
   - May find conserved regions despite lack of taxonomy

2. **Option B: Sub-cluster at lower identity**
   - Re-cluster the 184 "unknown" at 70% or 60% identity
   - Create smaller, more homogeneous groups
   - Design primers for each sub-cluster

3. **Option C: Skip unknown singletons**
   - Focus on the 112 taxonomically-annotated singletons
   - Accept reduced coverage of novel/environmental Amoebozoa

## Recommended Tier 2 Pipeline

### Step 1: Taxonomy Groups (15 groups, 279 sequences)

For each of the 15 taxonomy group FASTA files:

```bash
# Run MSA
mafft --auto family_Mastigamoebidae.fasta > family_Mastigamoebidae.aln.fasta

# Design primers
ppdesign primer main \
    --fasta-input family_Mastigamoebidae.aln.fasta \
    --output-dir primers_tier2/family_Mastigamoebidae \
    --conservation 0.4 \
    --amplicon-min 1000 \
    --tm-range 66 70

# BLAST validate
blastn -query primers_tier2/family_Mastigamoebidae/primers.fasta \
    -db blast_db/18S_ec_only \
    -outfmt 6 \
    > primers_tier2/family_Mastigamoebidae/blast_results.tsv
```

### Step 2: Handle "Unknown" Group

**Option A - Direct MSA** (try first):
```bash
# Attempt MSA on all 184
mafft --auto unknown.fasta > unknown.aln.fasta

# Check alignment quality
# If good, design primers; if poor, proceed to Option B
```

**Option B - Sub-clustering**:
```bash
# Re-cluster at 60%
vsearch --cluster_fast unknown.fasta \
    --id 0.60 \
    --centroids unknown_60pct_centroids.fasta \
    --uc unknown_60pct.uc \
    --sizeout

# Split and design primers per sub-cluster
```

### Step 3: True Ungrouped (17 sequences)

**Options:**
- Include in cross-clade universal primers
- Attempt individual primer design (low success expected)
- Skip (acceptable loss: 0.16% of total dataset)

## Location of Files

```
results/taxonomy_groups/
├── family_Mastigamoebidae.fasta       (58 seqs)
├── family_Hartmannellidae.fasta       (8 seqs)
├── family_Echinosteliidae.fasta       (5 seqs)
├── family_Acanthamoebidae.fasta       (3 seqs)
├── family_Liceaceae.fasta             (3 seqs)
├── unknown.fasta                      (184 seqs) ← NEEDS SPECIAL HANDLING
├── ungrouped_singletons.fasta         (17 seqs)  ← TRUE ORPHANS
└── ... (9 more family groups)
```

## Expected Outcomes

### Conservative Estimate
- Taxonomy groups: 8-12 successful primer pairs (80% success on groups with ≥3 sequences)
- Unknown group: 2-5 primer pairs (if sub-clustered)
- **Total Tier 2 primers: 10-17**

### Optimistic Estimate
- Taxonomy groups: 12-15 successful primer pairs
- Unknown group: 5-10 primer pairs
- **Total Tier 2 primers: 17-25**

## Combined Tier 1 + Tier 2 Coverage

| Tier | Clusters/Groups | Expected Primers | Sequences Covered |
|------|-----------------|------------------|-------------------|
| **Tier 1** (80% clusters) | 859 | ~700-800 | ~10,400 (97%) |
| **Tier 2** (taxonomy groups) | 15 | ~10-25 | ~200-280 (2-3%) |
| **Ungrouped** | 17 | 0 | 0 (0.16%) |
| **TOTAL** | 874 | **710-825** | **10,600-10,680 (99%+)** |

---

**Next Steps:**
1. Run Tier 1 primer design on 859 multi-sequence clusters
2. Run Tier 2 on 15 taxonomy groups
3. Decide on strategy for "unknown" group based on MSA quality
4. Assemble greedy panel from successful primers

**Status:** Taxonomy grouping complete, ready for Tier 2 primer design
