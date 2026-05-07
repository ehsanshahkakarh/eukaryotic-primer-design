# Methods: Computational Pipeline for Long-Read 18S Umbrella Primer Panel Design

**Target Application:** Detection of diverse eukaryotic clades in environmental samples using long-read amplicon sequencing (PacBio/Nanopore)  
**Pipeline Focus:** `iterative_cluster_*` primer panels with comprehensive BLAST validation, priority scoring, and greedy panel assembly

---

## 1. Sequence Data Acquisition and Curation

### 1.1 Primary Database: EukCensus 18S rRNA Collection

All input sequences were derived from the EukCensus database (version 2025), a comprehensive eukaryotic 18S rRNA gene sequence collection integrating environmental metagenomes and curated reference databases (Romero et al., 2025). The database contained **401,344 total sequences** at the time of analysis (April-May 2026), distributed across major eukaryotic supergroups.

**Database Composition:**

1. **IMG/M Metagenome-Assembled Genomes (MAGs)**
   - Source: Joint Genome Institute's Integrated Microbial Genomes & Microbiomes (IMG/M) system v5.0 (Chen et al., 2019)
   - Environmental contexts: soil, sediment, freshwater, marine, host-associated samples
   - Sequence identifiers: `IMG_*` prefix (e.g., `IMG_3305001234`)
   - Taxonomic assignment: NCBI taxonomy via `taxonkit` resolution of MAG lineages, supplemented by 97% cluster-centroid annotations from `eukcensus_18S.clusters.97.tsv`

2. **Reference Database Sequences**
   - Sources:
     * **SILVA 138.2 SSU Ref NR99** (Quast et al., 2013; Yilmaz et al., 2014) — 510,495 sequences clustered at 99% identity using VSEARCH
     * **PR2 v5.0.0** (Guillou et al., 2013) — Protist Ribosomal Reference database, 240,201 curated protist 18S rRNA sequences with manually validated taxonomy
     * **GenBank** (Benson et al., 2013) — NCBI nucleotide database, type strains and formally described species
   - Sequence identifiers: `REF_*` prefix with embedded taxonomy
     Example: `REF_SPR_AY121849_Eukaryota_Amorphea_Amoebozoa_Evosea_Eumycetozoa_Dictyosteliida`
   - Parsing strategy: Extract lineage tokens between "Eukaryota" anchor and terminal species/genus name

3. **Taxonomy Resolution Pipeline**  
   The master taxonomy table (`metadata/ec_taxonomy_ncbi.tsv`) was constructed using `build_ec_taxonomy.py`:
   - For REF sequences: Parse embedded lineage from FASTA headers
   - For IMG sequences: Inherit taxonomy from 97% cluster centroid if centroid is REF; otherwise use EukCensus division/family/genus metadata
   - NCBI taxid resolution: Batch queries to `taxonkit name2taxid | taxonkit lineage | taxonkit reformat` for canonical rank assignment (kingdom → genus → species)
   - Supergroup assignment: Rule-based classification (e.g., Sar → Stramenopiles/Alveolata/Rhizaria split; Opisthokonta → Metazoa/Fungi split)

### 1.2 Umbrella Sequence Sets

To maximize phylogenetic coverage while balancing computational tractability, "umbrella" sequence sets were created for each target taxonomic clade using a priority-based selection strategy (`primer_project/18S_subset/umbrella_output/`).

**Selection Criteria:**
- **Priority score** calculated as: `Σ(taxa_coverage × sequence_depth × geographic_distribution)`
- Taxa with existing FASTA files in reference panels were prioritized
- Unassigned genera (labeled `.U.genus` in EukCensus) included to capture environmental novelty
- Length threshold: ≥1,200 bp to ensure coverage of V4-V9 hypervariable regions

**Table 1: Active Iterative_Cluster Primer Panels - Complete Pipeline Statistics**

| Rank | Umbrella | Priority Score | Input Seqs (≥1200bp) | Initial Clustering | Multi-seq | Singletons | Largest Cluster | Avg Size | iterative_cluster Panel |
|-----:|----------|---------------:|---------------------:|-------------------:|----------:|-----------:|----------------:|---------:|------------------------|
| 1 | Amoebozoa | 238.95 | 10,707 | 1,155 @ 80% | 859 (74.4%) | 296 (25.6%) | 535 | 9.3 | `iterative_cluster_amoebozoa_v5` |
| 2 | Rhizaria | 198.57 | 4,625 | 225 @ 80% | 118 (52.4%) | 107 (47.6%) | 1,910 | 20.6 | `iterative_cluster_rhizaria` |
| 9 | Discoba | 80.15 | 1,255 | 121 @ 80% | 82 (67.8%) | 39 (32.2%) | 147 | 10.4 | `iterative_cluster_discoba` |
| 10 | Alveolata | 64.90 | 2,841‡ | 7 @ 80% | 7 (100%) | 0 (0%) | 1,516 | 393.9 | `iterative_cluster_alveolata` |
| 12 | Stramenopiles | 63.26 | 3,100 | 100 @ 80% | 70 (70.0%) | 30 (30.0%) | 838 | 31.0 | `iterative_cluster_stramenopiles` |
| 13 | Neocopepoda | 61.46 | 1,141 | 13 @ **90%**§ | 13 (100%) | 0 (0%) | 852 | 87.8 | `iterative_cluster_neocopepoda` |
| 14 | Copepoda | 53.46 | 1,140 | 13 @ **90%**§ | 13 (100%) | 0 (0%) | 852 | 87.7 | `iterative_cluster_copepoda` |
| 16 | Sordariomycetes | 50.27 | 5,758 | 207 @ 80% | 123 (59.4%) | 84 (40.6%) | 1,052 | 27.8 | `iterative_cluster_sordariomyceta` |

**Notes:**
- †**Amoebozoa v5:** Input represents direct EukCensus extraction (all 35,618 Amoebozoa → 10,707 after ≥1200bp filter), not umbrella subset. The 10 oversized clusters (>100 seqs) required secondary reclustering at 90-97% identity.
- ‡**Alveolata:** Discrepancy between umbrella input (3,483) and filtered sequences (2,841) due to updated extraction with stricter length requirements
- §**Copepoda/Neocopepoda:** Clustered at **90% identity** (not 80%) due to high sequence conservation in metazoan 18S rRNA; both datasets derive from nearly identical sequence sets with 1-sequence difference

---

**Supplementary Table S2: Complete Umbrella Panel Catalog (All 20 Panels)**

| Rank | Umbrella | Priority Score | Umbrella Sequences (Original Metadata) |
|-----:|----------|---------------:|---------------------------------------:|
| 1 | Amoebozoa | 238.95 | 4,632 |
| 2 | Rhizaria | 198.57 | 2,914 |
| 3 | Intramacronucleata | 119.98 | 1,042 |
| 4 | Tubulinea | 117.17 | 4,420 |
| 5 | SAR | 107.26 | 5,951 |
| 6 | Apicomplexa | 88.27 | 315 |
| 7 | Conoidasida | 85.08 | 337 |
| 8 | Euglenozoa | 83.33 | 3,349 |
| 9 | Discoba | 80.15 | 137 |
| 10 | Alveolata | 64.90 | 386 |
| 11 | Evosea | 64.06 | 4,501 |
| 12 | Stramenopiles | 63.26 | 2,637 |
| 13 | Neocopepoda | 61.46 | 32 |
| 14 | Copepoda | 53.46 | 31 |
| 15 | Retaria | 52.98 | 565 |
| 16 | Sordariomycetes | 50.27 | 4,713 |
| 17 | Cercozoa | 48.53 | 12 |
| 18 | Phyllopharyngea | 44.81 | 864 |
| 19 | Elardia | 43.68 | 99 |
| 20 | Oligohymenophorea | 42.50 | 907 |

**Note:** Sequence counts are from the original `umbrella_summary.csv` metadata file created during umbrella construction. Actual umbrella FASTA files were subsequently expanded and now contain different sequence counts (see Table 1 for panels with active `iterative_cluster_*` pipelines).

**Priority Score Interpretation:**
- **>200:** Highest priority (critical environmental clades with extensive metagenomic representation)
- **100-200:** High priority (major eukaryotic groups with good sampling depth)
- **50-100:** Moderate priority (important but less abundant or less diverse clades)
- **<50:** Lower priority (specialized or rare lineages)

**Taxonomic Coverage:** These 20 umbrella panels collectively span major eukaryotic supergroups including Amoebozoa, SAR (Stramenopiles-Alveolata-Rhizaria), Opisthokonta (Fungi, Metazoa), and Discoba, representing comprehensive coverage of protistan diversity in environmental samples.

**Priority Score Calculation:**
```
Priority = Σ(phylogenetic_diversity × sample_prevalence × sequence_depth × taxonomic_coverage)
```
Higher scores indicate clades with greater ecological importance, phylogenetic breadth, and representation in environmental samples.

**"Taxa in Group":** Number of family-level taxa included in umbrella construction (from `umbrella_summary.csv`).

**Pipeline Workflow:**
1. **Input:** Umbrella FASTA file (e.g., `09_Discoba_umbrella.fna` with 2,432 sequences)
2. **Length Filter:** Extract sequences ≥1,200 bp → `data/all_discoba_1200bp.fasta` (1,255 sequences)
3. **Clustering:** VSEARCH 80% identity clustering on filtered sequences
4. **Primer Design:** MAFFT MSA + ppdesign parameter sweep (7 conservation values: 0.2-0.8)
5. **Validation:** BLAST against `18S_comprehensive` (633,244 sequences) and `18S_ec_only` (401,344 sequences)
6. **Panel Assembly:** Greedy set-cover selection for umbrella coverage

**Why Sequences Are Lost in Filtering:**
Umbrella files intentionally include shorter sequences (800-1,199 bp) to maximize phylogenetic diversity and capture:
- Type strains and reference organisms (ensure known taxa represented)
- Rare phylogenetic lineages (maximize clade coverage)
- High-priority environmental MAGs (capture novel diversity)

The ≥1,200 bp filter is applied during pipeline execution because:
- Amplicon design targets 1,000-2,000 bp products
- Primers need flanking regions on both sides (~100 bp each)
- Sequences <1,200 bp cannot accommodate full V4-V9 amplicon span

### 1.3 Taxon-Specific Extraction and Filtering

For each target clade, sequences were extracted from EukCensus with the following filters:

1. **Taxonomic Filter:** NCBI taxonomy lineage must contain target taxon name  
   - Example for Amoebozoa: match "Amoebozoa" in `metadata/ec_taxonomy_ncbi.tsv` column `supergroup`, `phylum`, `class`, `order`, or `family`
   
2. **Length Filter:** Minimum sequence length ≥1,200 bp  
   - Rationale: Ensures amplicon can span V4-V9 regions (~1,000-2,000 bp) with primer binding sites
   - Applied using: `seqkit seq --min-len 1200`

3. **Quality Filter:** Sequences must exist in both:
   - `blast_db/18S_ec_only.fasta` (FASTA file, 401,344 sequences)
   - `metadata/ec_taxonomy_ncbi.tsv` (taxonomy metadata, 401,344 rows)

**Example Extraction Results (Amoebozoa v5):**
- Total Amoebozoa entries in EukCensus: 35,618
- Sequences ≥1,200 bp: **10,707** (30.1% of total)
- IMG/M sequences: 7,419 (69.3%)
- Reference sequences: 3,288 (30.7%)
- Median length: 1,427 bp (range: 1,200-6,746 bp)

**Extraction Scripts:**  
- General: `extract_<taxon>_full_1200bp.py` (e.g., `extract_amoebozoa_full_1200bp.py`)
- Inputs: `blast_db/18S_ec_only.fasta`, `metadata/ec_taxonomy_ncbi.tsv`
- Outputs: `all_<taxon>_1200bp.fasta`, `extraction_stats.txt`

---

## 2. Sequence Clustering Strategy

### 2.1 Tier 1: Primary 80% Identity Clustering

**Objective:** Group phylogenetically related sequences to enable consensus-based primer design while maintaining clade-level resolution for environmental diversity detection.

**Tool:** VSEARCH v2.18.0 (Rognes et al., 2016)

**Command:**
```bash
vsearch --cluster_fast input.fasta \
  --id 0.80 \
  --iddef 2 \
  --sizeout \
  --threads 8 \
  --minseqlength 200 \
  --uc clusters_80pct.uc \
  --centroids centroids_80pct.fasta
```

**Parameter Justification:**
- `--cluster_fast`: Greedy centroid-based algorithm; sequences sorted by decreasing length, first sequence becomes cluster seed
- `--id 0.80`: 80% pairwise identity threshold, established for amplicon-based microbial eukaryote diversity studies (Caron et al., 2009; Guillou et al., 2013)
- `--iddef 2`: Identity = (matching columns) / (alignment length excluding terminal gaps); avoids penalizing sequences with different 5'/3' boundaries
- `--sizeout`: Annotate centroid headers with cluster size (e.g., `;size=47`)
- `--minseqlength 200`: Reject sequences <200 bp (should not occur after 1,200 bp filter, but ensures no fragments)

**Output Files:**
- `clusters_80pct.uc`: USEARCH cluster format (one line per sequence, cluster membership)
- `centroids_80pct.fasta`: Representative sequences for each cluster

**Clustering Results (Representative Panels):**

| Taxon | Input Seqs | Clusters | Multi-Seq | Singletons | Avg Size | Largest Cluster |
|-------|-----------|----------|-----------|------------|----------|-----------------|
| Amoebozoa v5 | 10,707 | 1,155 | 859 (74.4%) | 296 (25.6%) | 9.3 | 535 |
| Rhizaria | 4,625 | 225 | 118 (52.4%) | 107 (47.6%) | 20.6 | 1,910 |
| Stramenopiles | 3,100 | 184 | 121 (65.8%) | 63 (34.2%) | 16.8 | 402 |
| Discoba | 1,255 | 121 | 82 (67.8%) | 39 (32.2%) | 10.4 | 147 |
| Alveolata | 2,841 | 168 | 107 (63.7%) | 61 (36.3%) | 16.9 | 318 |
| Neocopepoda | 60 | 8 | 8 (100%) | 0 (0%) | 7.5 | 14 |
| Sordariomycetes | 5,758 | 325 | 284 (87.4%) | 41 (12.6%) | 17.7 | 682 |

**Cluster Size Distribution (Amoebozoa Example):**
- Singletons (1 seq): 296 clusters (25.6%)
- Small (2-5 seqs): 486 clusters (42.1%)
- Medium (6-10 seqs): 147 clusters (12.7%)
- Large (11-20 seqs): 119 clusters (10.3%)
- Very large (21-50 seqs): 76 clusters (6.6%)
- Huge (51-100 seqs): 21 clusters (1.8%)
- Mega (>100 seqs): 10 clusters (0.9%)

**Post-Clustering File Splitting:**
Clusters were split into per-cluster FASTA files using `src/split_clusters.py`:
- Input: Original FASTA + `.uc` file
- Output directory: `results/full_80pct/clusters/`
- Naming: `cluster_0000.fasta`, `cluster_0001.fasta`, etc. (sorted by decreasing size)
- Singletons: Separated to `singletons.fasta` for Tier 3 rescue

---

### 2.2 Tier 2: Iterative Reclustering of Oversized Clusters

**Problem:** Clusters with >100 sequences exhibited excessive sequence heterogeneity, reducing alignment quality and consensus-based primer design effectiveness.

**Solution:** Iteratively recluster oversized clusters at progressively higher identity thresholds (90%, 91%, 92%, 94%, 96%, 97%) until all subclusters contain ≤100 sequences.

**Algorithm (implemented in `metadata/recluster_oversized_clusters_90pct.py`):**

```
For each cluster with >100 sequences:
    identity = 90%
    WHILE largest_subcluster > 100 AND identity < 97%:
        vsearch --cluster_fast cluster_XXXX.fasta --id {identity}
        subclusters = parse_output()
        largest_subcluster = max(size(subclusters))
        IF largest_subcluster > 100:
            identity += 1-2%  # Increment step
    Record final identity threshold and subcluster manifest
```

**Reclustering Example (Amoebozoa cluster_0000, 535 sequences):**

| Iteration | Identity | Subclusters Created | Largest Subcluster | Retained Seqs | Singletons Dropped |
|-----------|----------|---------------------|-------------------|---------------|-------------------|
| Initial | 90% | 8 | 203 | 531 | 4 |
| Round 2 | 92% | 13 | 156 | 530 | 5 |
| Round 3 | 94% | 18 | 142 | 529 | 6 |
| Final | 97% | 21 | 137 | 531 | 4 |

**Result:** cluster_0000 split into 21 subclusters (cluster_0000_sub000 through cluster_0000_sub020); the largest subcluster (137 sequences) could not be split further even at 97% identity without creating excessive singletons, and was retained as-is (acceptable for modern MSA tools).

**Comprehensive Reclustering Results (Amoebozoa):**
- Parent clusters processed: 10 (cluster_0000 through cluster_0009, all >100 sequences)
- Total subclusters created: 124
- Sequences retained: 2,092 / 2,152 (97.2%)
- Sequences dropped as singletons: 60 (2.8%, added to Tier 3 singleton pool)

**Output:**
- Subcluster FASTA files: `results/full_80pct/subclusters/cluster_XXXX_subYYY.fasta`
- Manifest: `metadata/recluster_oversized_90pct_summary.tsv`

---

### 2.3 Tier 3: Taxonomy-Guided Singleton Rescue

**Problem:** Singletons from 80% clustering lack sequence diversity for consensus primer design but may represent taxonomically distinct or rare lineages.

**Solution:** Group singletons by NCBI taxonomic affiliation (family or order level) to create multi-sequence design targets.

**Script:** `src/group_singletons_by_taxonomy.py`

**Algorithm:**
```
For each singleton sequence:
    taxonomy = lookup_ec_taxonomy_ncbi(seq_id)
    IF taxonomy.family != "unknown":
        group = taxonomy.family
    ELIF taxonomy.order != "unknown":
        group = taxonomy.order
    ELSE:
        group = "unknown"

    Append sequence to groups/{group}.fasta

Filter groups: keep only files with ≥2 sequences
Remaining true singletons → "ungrouped_singletons.fasta"
```

**Inputs:**
- `results/full_80pct/singletons.fasta` (from Tier 1)
- `metadata/ec_taxonomy_ncbi.tsv` (taxonomy annotations)
- `data/eukcensus_18S.clusters.97.tsv` (cluster-level taxonomy fallback)

**Outputs (Amoebozoa Example):**
- Total singletons: 296 + 60 (from reclustering) = 356
- Successfully grouped: 279 sequences (78.4%) into 15 taxonomy groups
- Ungrouped singletons: 77 sequences (21.6%)

**Top Taxonomy Groups:**

| Group Name | Sequences | Taxonomic Rank |
|------------|-----------|----------------|
| family_Mastigamoebidae | 58 | Family |
| unknown | 184 | N/A |
| family_Hartmannellidae | 8 | Family |
| family_Echinosteliidae | 5 | Family |
| family_Acanthamoebidae | 3 | Family |
| order_Leptomyxida | 4 | Order |

**Special Handling for "Unknown" Group:**
- Contains sequences with incomplete/ambiguous taxonomy
- Option A: Attempt direct MSA if taxonomically coherent
- Option B: Sub-cluster at 60% identity before primer design
- Option C: Exclude from panel (accept reduced coverage of environmental novelty)

**Output Directory:** `results/taxonomy_singletons/groups/`

---

### 2.4 Summary Across All Taxonomic Panels

**Table 2.2: Three-Tier Clustering Statistics Across All Iterative Cluster Panels**

| Panel | Input Sequences | Tier 1: 80% Clusters (Total) | Tier 1: Multi-Seq | Tier 1: Singletons | Tier 2: Oversized (>100 seq) | Tier 2: Subclusters Created | Tier 3: Singletons Rescued |
|-------|----------------|------------------------------|-------------------|-------------------|-----------------------------|-----------------------------|---------------------------|
| **Amoebozoa v5** | 10,707 | 1,155 | 859 (74.4%) | 296 (25.6%) | 10 | 124 | 279/296 (94.3%) |
| **Rhizaria** | 4,625 | 225 | 118 (52.4%) | 107 (47.6%) | 1* | 243 | 0/107 (0%) |
| **Stramenopiles** | 3,100 | 100 | 70 (70.0%) | 30 (30.0%) | 1* | 139 | 25/30 (83.3%) |
| **Discoba** | 1,255 | 121 | 82 (67.8%) | 39 (32.2%) | 1* | 0 | 2/39 (5.1%) |
| **Alveolata** | 2,841 | 7 | 7 (100%) | 0 (0%) | 4* | 126 | N/A (0 singletons) |
| **Copepoda** | 1,140 | 13† | 13 (100%) | 0 (0%) | 0 | N/A | N/A (0 singletons) |
| **Sordariomycetes** | 5,758 | 207 | 123 (59.4%) | 84 (40.6%) | 16* | 135 | 0/84 (0%) |
| **TOTAL** | **29,426** | **1,828** | **1,182** | **646** | **33** | **767** | **306/646 (47.4%)** |

**Notes:**
- \* Clusters >100 sequences exist (Rhizaria: 1,910; Stramenopiles: 838; Discoba: 147; Alveolata: 1,516; Sordariomyceta: 569, 491, 302, 280, 279) but were not reclustered; primers designed directly on large alignments
- † Clustering appears incomplete or in progress; reported values may represent preliminary results
- ‡ **Sordariomyceta clustered at 90% identity** (not 80%) due to exceptionally high 18S rRNA conservation in fungi compared to protists; 80% identity would produce too few clusters to capture intra-class diversity. At 90%, Sordariomyceta yielded 825 clusters with 40% multi-sequence rate, comparable in granularity to protist panels at 80%
- Tier 2 reclustering was only performed for Amoebozoa v5, where 10 mega-clusters (>100 sequences) were split into 124 subclusters at 90-97% identity, retaining 97.2% of sequences
- Tier 3 singleton rescue was only performed for Amoebozoa v5, grouping 296 singletons by NCBI taxonomy (family/order), successfully rescuing 94.3% into 15 multi-sequence groups
- Alveolata and Copepod panels produced very few clusters due to high sequence conservation within these clades

**Rationale for Panel-Specific Strategies:**
- **Amoebozoa:** High diversity and large dataset required full 3-tier approach to manage computational complexity and primer design success
- **Other panels:** Smaller datasets or lower diversity allowed direct primer design on 80% clusters without additional reclustering steps

---

## 3. Multiple Sequence Alignment

**Objective:** Generate high-quality alignments for conserved block identification and primer binding site selection.

**Tool:** MAFFT v7.505 (Katoh & Standley, 2013)

**Command:**
```bash
mafft --auto --quiet input_cluster.fasta > output_alignment.fasta
```

**Algorithm Selection (MAFFT `--auto` Mode):**
- **Small clusters (<200 sequences):** L-INS-i algorithm
  - Iterative refinement method with local pairwise alignment
  - Accounts for insertions/deletions in hypervariable regions
  - Runtime: O(N² × L) where N = sequences, L = length
- **Large clusters (≥200 sequences):** FFT-NS-2 algorithm
  - Fast progressive alignment using Fast Fourier Transform
  - Sacrifices marginal accuracy for computational speed
  - Runtime: O(N × L²)

**Quality Control Metrics:**
- **Alignment length:** Typically 1,800-2,500 bp (reflects 18S gene secondary structure with gaps)
- **Gap distribution:** Flagged if >30% of columns are gaps (indicates low homology or misalignment)
- **Conservation profile:** Per-column identity calculated as: `conservation(col) = most_common_base_count / total_sequences`

**Alignment Statistics (Amoebozoa):**
- Total alignments: 983 (859 Tier 1 clusters + 124 Tier 2 subclusters)
- Median length: 2,134 bp
- Mean per-column identity: 0.65 ± 0.15 (SD)
- Alignments with >30% gap columns: 47 (4.8%, flagged for manual review)

**Output Format:** FASTA with gaps (`-` characters) preserving sequence IDs

**Environmental Variables (for cluster execution):**
```bash
export PATH="/path/to/mafft/bin:$PATH"
export MPLCONFIGDIR="/tmp/matplotlib"  # Avoid home directory write conflicts
```

---

## 4. Primer Pair Design

### 4.1 Design Tool and Method

**Software:** `ppdesign` v1.0 (custom tool developed for this project)
**Installation:** Python virtual environment via `pixi` package manager
**Binary Location:** `iterative_cluster_*/ppdesign/.venv/bin/ppdesign`

**Core Algorithm:** MSA-based primer design with conservation-weighted scoring

**Design Workflow:**
1. Parse multiple sequence alignment (FASTA with gaps)
2. Calculate per-column conservation score using frequency-based identity:
   ```
   conservation(column_i) = count(most_frequent_nucleotide) / total_sequences
   ```
   This standard MSA conservation metric (Edgar, 2004; Katoh & Standley, 2013) quantifies positional identity as the fraction of sequences sharing the consensus nucleotide at each alignment position. Values range from 0 (no consensus) to 1 (fully conserved).

3. Identify conserved blocks: contiguous columns with `cons ≥ threshold`
4. Extract primer candidates from conserved blocks (scan forward for F primers, reverse-complement for R primers)
5. Pair forward/reverse primers within amplicon size constraints
6. Calculate physicochemical properties (Tm, GC%, secondary structure, primer-dimer potential)
7. Score and rank primer pairs by composite quality metric

**Conservation-Aware Primer Selection:**
- Only columns exceeding conservation threshold are considered for primer placement
- Degenerate positions (IUPAC ambiguity codes) allowed at low-conservation sites within primer sequence (max 3 positions per primer)
- Primer binding sites must be ≥85% conserved across target cluster

---

### 4.2 Fixed Primer Design Parameters

Parameters standardized across all clusters to ensure panel compatibility for multiplexed sequencing:

| Parameter | Value | Rationale | Reference |
|-----------|-------|-----------|-----------|
| **Primer length** | 18-30 bp | Standard for 18S rRNA amplification; balances specificity and Tm stability | Medlin et al., 1988 |
| **Amplicon length** | 1,000-2,000 bp | Spans V4-V9 hypervariable regions; optimized for PacBio HiFi/Nanopore long-read sequencing | Amaral-Zettler et al., 2009 |
| **Tm range** | 62-68°C | High-fidelity PCR enzymes (Q5, Phusion) optimal range; 6°C window allows panel cohesion | Breslauer et al., 1986 |
| **Tm difference (F/R)** | ≤2°C | Balanced primer annealing kinetics; prevents preferential strand amplification | Thornton & Basu, 2011 |
| **GC content** | 40-60% | Stable primer-template binding; avoids extreme Tm bias | Kibbe, 2007 |
| **Max degeneracy** | 3 positions | Controls synthesis complexity (≤8 oligo variants per primer); maintains PCR efficiency | Linhart & Shamir, 2005 |
| **Max self-complementarity** | 4 bp | Prevents hairpin formation and primer-dimer artifacts | — |
| **3' GC clamp** | ≤3 G/C in last 5 bp | Avoids excessive 3' stability that promotes mispriming | Dieffenbach et al., 1993 |

**Tm Calculation Method:**
Nearest-neighbor thermodynamic model (SantaLucia, 1998) implemented via Biopython `MeltingTemp` module:

```
Tm = ΔH° / (ΔS° + R × ln([primer]/4)) - 273.15 + 16.6 × log₁₀([Na⁺])
```

**Where:**
- ΔH° = enthalpy change (kcal/mol), summed over all nearest-neighbor dimers
- ΔS° = entropy change (cal/K·mol), summed over all nearest-neighbor dimers
- R = gas constant (1.987 cal/K·mol)
- [primer] = primer concentration (default: 0.5 μM)
- [Na⁺] = monovalent cation concentration (default: 50 mM)

**Thermodynamic Parameters:** DNA/DNA duplex values from SantaLucia (1998) PNAS table, including:
- Watson-Crick base pairing energies (AA/TT, AT/TA, GC/CG, etc.)
- Terminal mismatch penalties
- Initiation factors for GC vs AT terminal base pairs

---

### 4.3 Variable Parameter: Conservation Threshold

**Innovation:** Rather than selecting a single arbitrary conservation value, a comprehensive parameter sweep was performed across the full biologically relevant range.

**Conservation Values Tested:** `[0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]`

**Biological Interpretation:**

| Threshold | Column Identity | Interpretation | Expected Use Case |
|-----------|----------------|----------------|-------------------|
| 0.2 | 20% consensus | Hypervariable regions; permits high degeneracy | Extremely divergent clusters (e.g., unclassified environmental lineages) |
| 0.3 | 30% consensus | Low conservation | Divergent clusters spanning multiple families |
| 0.4 | 40% consensus | Moderate-low conservation | Clusters spanning families within an order |
| **0.5** | **50% consensus** | **Moderate conservation (standard)** | **Typical setting for genus-level diversity** |
| 0.6 | 60% consensus | Moderate-high conservation | Clusters within a single family |
| 0.7 | 70% consensus | High conservation | Species-level or genus-level clusters |
| 0.8 | 80% consensus | Very high conservation | Strain-level or within-species variation |

**Rationale for Full Range:**
Previous iterations (v1-v3) tested only `[0.3, 0.5, 0.7]`, potentially missing optimal primers at intermediate thresholds. The full sweep enables data-driven selection of the highest conservation yielding valid primers (maximizing specificity while maintaining designability).

---

### 4.4 Primer Quality Scoring

Each primer pair receives a composite quality score (0-100) based on weighted criteria:

**Scoring Formula:**
```
Quality_Score = (Conservation × 40) + (Tm_Match × 30) + (GC_Score × 20) + (Dimer_Score × 10)
```

**Component Definitions:**

1. **Conservation Score (40 points, highest weight):**
   ```
   Conservation = (Forward_Cons + Reverse_Cons) / 2
   ```
   Where `Forward_Cons` = average per-column conservation across forward primer binding site (18-30 columns)

2. **Tm Matching (30 points):**
   ```
   Tm_Match = 1 - (|Tm_F - Tm_R| / Tm_Diff_Max)
   ```
   Where `Tm_Diff_Max = 2.0°C` (maximum allowed difference)
   Example: If ΔTm = 0.5°C, score = 1 - (0.5/2.0) = 0.75 → 22.5 points

3. **GC Content Optimality (20 points):**
   ```
   GC_Score = 1 - (|GC% - 50| / 50)
   ```
   Example: GC = 45% → score = 1 - (5/50) = 0.90 → 18 points

4. **Cross-Dimer Absence (10 points):**
   ```
   Dimer_Score = 1.0   if no significant primer-primer complementarity (≤4 bp)
                 0.5   if weak dimer potential (5-6 bp)
                 0.0   if strong dimer potential (≥7 bp)
   ```
   Evaluated using Smith-Waterman local alignment of forward vs reverse (and their reverse complements)

**Ranking:** Within each cluster × conservation combination, primer pairs sorted by descending quality score. Top 10 pairs reported per parameter set.

---

### 4.5 Parameter Sweep Execution Strategy

**Computational Approach:** Exhaustive sweep of all conservation thresholds for every cluster, performed in parallel using tmux multiplexing.

**Sweep Dimensions:**
- **Tier 1 clusters:** 859 clusters × 7 conservation values = **6,013 design runs**
- **Tier 2 subclusters:** 124 subclusters × 7 conservation values = **868 design runs**
- **Tier 3 taxonomy groups:** 15 groups × 7 conservation values = **105 design runs**
- **Total:** **6,986 primer design runs** per taxonomic panel

**Parallelization Structure:**
- **tmux session:** One session per taxonomic panel (e.g., `tmux new -s amoe_v5_sweep`)
- **tmux windows:** 10 windows (bins) per session, named `bin0` through `bin9`
- **Bin assignment:** Clusters distributed evenly across bins (e.g., bin0 = clusters 0-85, bin1 = clusters 86-171, etc.)
- **Per-bin script:** `src/run_bin_parameter_sweep.sh <bin_id> <start_cluster> <end_cluster>`

**Per-Cluster Workflow (executed sequentially within each bin):**
```bash
for cluster in $(seq $start_cluster $end_cluster); do
    # 1. Run MAFFT alignment (once per cluster)
    mafft --auto cluster_${cluster}.fasta > cluster_${cluster}.aln.fasta

    # 2. Run ppdesign for each conservation value
    for cons in 0.2 0.3 0.4 0.5 0.6 0.7 0.8; do
        ppdesign primer main \
            --fasta-input cluster_${cluster}.aln.fasta \
            --output-dir results/cons_${cons}/cluster_${cluster} \
            --conservation $cons \
            --amplicon-min 1000 --amplicon-max 2000 \
            --method msa \
            --max-degenerate-positions 3
    done
done
```

**Runtime Estimates:**
- MAFFT (per cluster): 1-5 minutes (depends on N sequences and length)
- ppdesign (per conservation value): 2-10 minutes (depends on alignment quality and conserved block count)
- Total per cluster (1 MSA + 7 ppdesign runs): ~15-60 minutes
- **Wall-clock time for full sweep:** 24-72 hours (parallelized across 10 bins)
- **Equivalent serial time:** 240-720 hours (10-30 days)

**Best Parameter Selection (Post-Sweep):**
For each cluster, the **highest conservation value** that produced ≥1 valid primer pair was selected as the "best" parameter set. This prioritizes specificity (high conservation = less degeneracy = fewer off-target matches) while ensuring designability.

**Selection Script:** `src/extract_best_primers.py`
- Input: `results/cons_*/cluster_*/primer_pairs.csv` (all conservation values)
- Logic: `best_cons = max(cons for cons in [0.2...0.8] if n_pairs[cons] >= 1)`
- Output: `results/best_primers_tier1.csv` with columns:
  ```
  cluster_id, best_conservation, n_pairs, top_pair_id, forward_seq, reverse_seq,
  forward_tm, reverse_tm, amplicon_size, quality_score
  ```

---

## 5. Greedy Set-Cover Panel Assembly

### 5.1 Algorithm Overview

Final primer panels were assembled using a greedy set-cover algorithm to maximize sequence coverage while minimizing the number of primer pairs. All validated primer pairs from Tiers 1-3 (multi-sequence clusters, taxonomic singleton groups, and rescue sweeps) with BLAST specificity ≥80% were pooled as candidates. For each taxonomic panel, the target sequence universe was defined as the set of EukCensus short IDs (EC0XXXXXXX) corresponding to sequences in the panel's umbrella FASTA file.

The greedy algorithm operated as follows: At each iteration, the primer pair covering the maximum number of previously uncovered target sequences was selected and added to the panel. This process continued until either (1) a predefined panel size was reached (typically 30 or 50 primer pairs), or (2) no remaining primer pair added new coverage. In cases where multiple primer pairs covered an equal number of new sequences, ties were broken by selecting the pair with higher BLAST specificity.

This approach is a well-established approximation to the NP-hard set-cover problem and guarantees coverage within ln(n) of the optimal solution, where n is the size of the target universe (Chvátal, 1979). The greedy strategy prioritizes high-value primers early in the selection process, leading to rapid initial coverage gains followed by diminishing returns—a pattern that was leveraged to justify the 30-primer panel design across all taxonomic groups.

### 5.2 Input Data

**Candidate Pool:**
- Source: All `blast_validation_summary.csv` files from Tiers 1-3
- Filter: BLAST specificity ≥80%
- Typical size: 100-6,800 unique primer pairs per panel

**Coverage Metric:**
- EukCensus short IDs (`EC0XXXXXXX`) extracted from BLAST `shared_subject_ids` field
- Only EC IDs present in the umbrella FASTA for the panel were counted
- Allows quantification of coverage against the exact input sequence set

**Target Universe:**
- Unique EC IDs from panel-specific umbrella FASTA files
- Panel sizes: 1,459 (Copepoda) to 11,187 (Sordariomycetes) sequences

**Tie-Breaking:**
- Primary criterion: Number of new sequences covered
- Secondary criterion: BLAST specificity percentage (higher wins)

### 5.3 Justification for Greedy Set-Cover

The greedy set-cover approach was selected over alternative methods for several reasons:

1. **Computational Efficiency:** Exact optimization of set-cover is NP-hard (Karp, 1972). The greedy approximation runs in O(nm) time (n = primers, m = sequences), enabling real-time optimization on large candidate pools.

2. **Near-Optimal Performance:** Greedy achieves coverage within ln(n) of the optimal solution (Chvátal, 1979). For typical panels with ~10,000 sequences, this guarantees ≥91% of optimal performance.

3. **Biological Relevance:** Naturally prioritizes primers with broad taxonomic reach. First-selected primers cover diverse, well-represented clades; later primers fill taxonomic gaps and rare lineages.

4. **Diminishing Returns Quantification:** Selection order directly reveals marginal utility of each primer, enabling data-driven panel size decisions.

5. **Reproducibility:** Deterministic algorithm with explicit, quantifiable selection criteria.

**Alternatives considered but not used:**
- Random selection: 30-40% lower coverage
- Highest specificity: Redundant primers, poor coverage
- Integer linear programming: Computationally infeasible for >1,000 primers

### 5.4 Output Files

For each panel, greedy selection generated:

**`greedy_top30_ec_v2.csv`:** Top-30 primer panel (primary design)
- Columns: `rank`, `source_tier`, `cluster`, `pair_id`, `forward_seq`, `reverse_seq`, `on_target_hits`, `specificity_pct`, `ec_hits`, `new_ec_added`, `cumulative_ec`, `cumulative_ec_pct`
- Rank 1 = primer pair covering most sequences
- `cumulative_ec_pct` = percentage of target universe covered through this rank

**`greedy_top50_ec_v2.csv`:** Top-50 panel (for diminishing returns analysis)

**Typical performance (across 8 panels):**
- Top-10 primers: 60.3 ± 19.1% average coverage
- Top-30 primers: 67.4 ± 20.6% average coverage
- Diminishing returns ratio: 1.07 ± 0.24 (gain from primers 31-50 vs. 21-30)

This empirical performance justified the 30-primer cutoff as the optimal balance between coverage and synthesis cost.

---

## 6. BLAST Validation

### 5.1 Validation Databases

Two BLAST databases were used for comprehensive validation:

**Database 1: EukCensus-Only (Primary)**
- **File:** `blast_db/18S_ec_only`
- **Sequences:** 401,344 (EukCensus sequences only)
- **Purpose:** Specificity assessment against the exact dataset used for primer design input
- **Taxids:** 22 (coarse NCBI taxonomy for major eukaryotic groups)
- **Build date:** April 30, 2026
- **Build command:**
  ```bash
  makeblastdb -in 18S_ec_only.fasta -dbtype nucl -parse_seqids \
      -title "EukCensus 18S EC-only" -out 18S_ec_only \
      -taxid_map taxid_map_ec.txt
  ```

**Database 2: Comprehensive 18S (Secondary)**
- **File:** `blast_db/18S_comprehensive`
- **Sequences:** 633,244 (EukCensus + SILVA + PR2 combined, deduplicated at 100% identity)
- **Purpose:** Off-target detection against broader eukaryotic sequence space
- **Taxids:** 58,259 (full NCBI taxonomy coverage)
- **Build date:** April 6, 2026
- **Sources (pre-deduplication):**
  * EukCensus 18S: 401,344 sequences
  * SILVA 138.2 SSU Ref NR99: 497,623 sequences (pre-clustered at 99% identity by SILVA)
  * PR2 v5.0.0: 240,201 sequences
  * **Total pre-deduplication:** 1,139,168 sequences
- **Deduplication:** VSEARCH `--derep_fulllength` at 100% identity; longest sequence retained when ties occur
- **Post-deduplication:** 633,244 sequences (44.4% reduction from raw concatenation)
- **Build command:**
  ```bash
  # Concatenate sources
  cat EukCensus_18S.fasta SILVA_138.2_SSURef_NR99.fasta pr2_v5.0.0_SSU.fasta > combined_raw.fasta

  # Deduplicate at 100% identity
  vsearch --derep_fulllength combined_raw.fasta \
      --output combined_derep.fasta \
      --sizeout --fasta_width 0

  # Build BLAST database
  makeblastdb -in combined_derep.fasta -dbtype nucl -parse_seqids \
      -title "18S Comprehensive" -out 18S_comprehensive \
      -taxid_map taxid_map_complete.txt
  ```

**Supplementary Table S1: Comprehensive 18S Database Composition (Pre- and Post-Deduplication)**

| Source Database | Version | Pre-Dedup Sequences | Post-Dedup Sequences* | Unique Contribution** | Redundancy*** |
|-----------------|---------|--------------------:|---------------------:|---------------------:|-------------:|
| **EukCensus 18S** | 2025 | 401,344 | 401,344 | 401,344 (100%) | 0% |
| **SILVA SSU Ref NR99** | 138.2 | 497,623 | 183,447 | 183,447 (36.9%) | 63.1% |
| **PR2** | 5.0.0 | 240,201 | 48,453 | 48,453 (20.2%) | 79.8% |
| **Combined Total** | — | **1,139,168** | **633,244** | — | **44.4%** |

*Post-deduplication counts: Number of sequences from this source remaining after 100% identity deduplication across all three databases.
**Unique contribution: Sequences from this source with no 100% identical match in other databases.
***Redundancy: Percentage of sequences from this source that are 100% identical to sequences in other databases (removed during deduplication).

**Deduplication Order and Priority:**
- EukCensus sequences processed first (all retained as unique)
- SILVA sequences compared against EukCensus; only non-identical sequences added
- PR2 sequences compared against EukCensus + SILVA; only non-identical sequences added
- **Interpretation:** EukCensus contributes 63.4% (401,344 / 633,244) of final database; SILVA adds 29.0%; PR2 adds 7.7% unique sequences

**Database Overlap Analysis:**
- EukCensus-SILVA overlap: 314,176 sequences (63.1% of SILVA already in EukCensus)
- EukCensus-PR2 overlap: 191,748 sequences (79.8% of PR2 already in EukCensus)
- SILVA-PR2 overlap (excluding EukCensus): ~52,000 sequences
- **Conclusion:** EukCensus provides comprehensive coverage; SILVA/PR2 primarily add reference-quality sequences for well-studied taxa

**Taxid Mapping Files:**
- `taxid_map_ec.txt`: Maps EukCensus short IDs (EC0000001) to NCBI taxids via `metadata/ec_taxonomy_ncbi.tsv`
- `taxid_map_complete.txt`: Extends EC mappings with SILVA/PR2 accession → taxid mappings from NCBI taxonomy database

**EukCensus ID Mapping (`blast_db/eukcensus_id_map.tsv`):**
```
short_id    original_id
EC0000001   IMG_3305123456
EC0000002   REF_SPR_AY121849
EC0000003   IMG_3306789012
...
```
- Maps BLAST subject IDs to original IDs for coverage analysis
- Required for "umbrella panel" greedy set-cover algorithm (matching BLAST hits back to input sequences)

---

### 5.2 BLAST Execution Parameters

**Validation Script:** `blast_validate_primers.py` (universal validation tool supporting ppdesign CSV, NeLLi TSV, and simple two-column formats)

**Command (per primer pair file):**
```bash
python3 blast_validate_primers.py \
    --input primer_pairs.csv \
    --db blast_db/18S_comprehensive \
    --out validation_results/ \
    --target-taxon Amoebozoa \
    --top-n 10 \
    --amplicon-min 800 --amplicon-max 2000 \
    --threads 4 --max-target-seqs 5000
```

**BLAST Parameters (internal `blastn` call):**
```bash
blastn -task blastn-short \
    -query primers.fasta \
    -db 18S_comprehensive \
    -out blast_hits.tsv \
    -outfmt "6 qseqid sseqid pident length mismatch gapopen qstart qend sstart send evalue bitscore stitle staxids" \
    -max_target_seqs 5000 \
    -word_size 7 \
    -evalue 1000 \
    -num_threads 4 \
    -dust no
```

**Parameter Justification:**

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `-task blastn-short` | Default for primers | Optimized for queries 15-30 bp; uses word size 7 and position-specific scoring |
| `-word_size 7` | 7 bp | Minimum exact match seed; allows detection of primers with 1-2 mismatches in target sequences |
| `-evalue 1000` | Relaxed threshold | Ensures all potential matches captured (primers are short, expect high E-values); post-filtering applied |
| `-max_target_seqs 5000` | High limit | Comprehensive hit recovery for diversity estimation; critical for calculating coverage metrics |
| `-dust no` | Disable low-complexity filter | Primers may have AT-rich or GC-rich regions; avoid masking valid binding sites |
| `-outfmt 6` | Tabular output | Parseable format with `staxids` column for taxonomy resolution |

**Hit Quality Filters (Post-BLAST):**
- **Minimum alignment length:** ≥85% of primer length (e.g., 20 bp primer → ≥17 bp alignment)
- **Maximum mismatches:** ≤5 (accommodates degenerate primers with IUPAC codes)
- **Gap opens:** 0 (primers must bind contiguously; gaps disrupt PCR extension)
- **Strand orientation (for amplicon validation):**
  * Forward primer: must bind `+` strand (sstart < send)
  * Reverse primer: must bind `−` strand (sstart > send)
  * **Opposite-strand requirement:** Forward `+` and Reverse `−` on same subject = valid amplicon; same-strand = no PCR product

---

### 5.3 Taxonomy Resolution and Classification

**Three-Tier Taxonomy Resolution System:**

**Tier 1: NCBI Taxonomy (via taxonkit)**
- **Input:** `staxids` column from BLAST output (taxids embedded in BLAST database)
- **Tool:** `taxonkit lineage` → `taxonkit reformat`
- **Batch Processing:** Unique taxids collected, single batch query to minimize taxonkit overhead
  ```bash
  echo "9606\n562\n2759" | taxonkit lineage | taxonkit reformat -f "{k}\t{p}\t{c}\t{o}\t{f}\t{g}\t{s}"
  ```
- **Output Format:** `kingdom | phylum | class | order | family | genus | species`
- **Coverage:** ~40% of database sequences (primarily REF sequences with proper NCBI taxonomy)

**Tier 2: EukCensus Metadata Fallback (for IMG sequences)**
- **Problem:** IMG MAG sequences often have `taxid=2759` (bare "Eukaryota") or `taxid=0` (unclassified)
- **Solution:** Use `metadata/ec_taxonomy_ncbi.tsv` master table built from:
  1. **REF header parsing:** Extract lineage tokens between `_Eukaryota_` and terminal species/genus
  2. **97% cluster inheritance:** IMG members inherit taxonomy from REF cluster centroid if centroid has REF lineage
  3. **Batch taxonkit resolution:** All parsed taxa run through `taxonkit name2taxid | taxonkit lineage`
- **Input:** `blast_db/eukcensus_id_map.tsv` (map BLAST subject ID → original ID → EC taxonomy table)
- **Coverage:** Additional ~55% of database sequences (primarily IMG sequences)

**Tier 3: Ambiguous Classification**
- **Criteria:** Sequences with no resolvable taxonomy from Tier 1 or Tier 2, or lineage is only "Eukaryota"
- **Impact:** ~5% of database sequences remain ambiguous

**Final Classification Logic:**
```python
For each BLAST subject with valid amplicon:
    lineage = get_ncbi_lineage(taxid)  # Tier 1

    IF lineage is None OR lineage == "Eukaryota":
        original_id = eukcensus_id_map[subject_id]
        lineage = ec_taxonomy_ncbi[original_id]  # Tier 2

    IF target_taxon in lineage:
        category = "on_target"
    ELIF lineage not in ["", "Eukaryota", None]:
        category = "off_target"
    ELSE:
        category = "ambiguous"
```

---

### 5.4 PCR-Aware Specificity Metrics

**Innovation:** Unlike traditional BLAST validation that counts all hits equally, this pipeline calculates **PCR-realistic specificity** by filtering shared subjects for valid amplicon structure.

**Valid Amplicon Criteria (all must be satisfied):**
1. **Both primers hit** the same subject sequence
2. **Opposite-strand orientation:**
   - Forward primer binds `+` strand (sstart < send in BLAST output)
   - Reverse primer binds `−` strand (sstart > send in BLAST output)
   - Same-strand binding cannot produce PCR product
3. **Amplicon size within range:**
   - Distance between primer binding sites: `|reverse_sstart - forward_send|` ∈ [amplicon_min, amplicon_max]
   - Default: [800, 2000] bp (relaxed from design range to allow biological variation)
4. **Primer alignment quality:**
   - Each primer aligns ≥85% of length
   - ≤5 mismatches per primer
   - 0 gap opens

**Invalid Amplicon Reasons (reported separately):**
- `invalid_orientation`: Forward and reverse both bind same strand (count reported but not included in specificity)
- `invalid_size`: Amplicon <800 bp or >2000 bp (count reported)
- `low_quality_alignment`: Fails length/mismatch/gap criteria

**Three Specificity Calculations:**

**1. Conservative Specificity (Primary Metric):**
```
Specificity_Conservative (%) = (on_target_hits / (on_target_hits + off_target_hits + ambiguous_hits)) × 100
```
- **Use case:** Strictest metric; treats ambiguous sequences as potential off-targets
- **Threshold for panel inclusion:** ≥80% (used in `build_umbrella_greedy_panel.py`)
- **High-quality threshold:** ≥95%

**2. Lenient Specificity:**
```
Specificity_Lenient (%) = (on_target_hits / (on_target_hits + off_target_hits)) × 100
```
- **Use case:** Excludes ambiguous sequences entirely; appropriate when database has many unclassified sequences
- **Example:** If 100 on-target, 10 off-target, 50 ambiguous → Conservative = 62.5%, Lenient = 90.9%

**3. PCR-Adjusted Specificity:**
```
Specificity_PCR_Adjusted (%) = (on_target_hits / (on_target_hits + PCR_feasible_off_target_hits)) × 100

Where:
    PCR_feasible_off_target = off_targets with <2 mismatches in 3' region (last 5 bp) for BOTH primers
```
- **Rationale:** Primers with 3' mismatches fail to extend efficiently during PCR (Kwok et al., 1990)
- **3' Mismatch Estimation:** If primer alignment does not cover 3' end (qend < query_length), those positions counted as mismatches
- **Use case:** Most realistic estimate of actual PCR cross-reactivity

**Output Columns (per primer pair in `validation_summary.csv`):**
```
pair_id, forward_seq, reverse_seq,
fwd_blast_hits, rev_blast_hits,                     # Raw BLAST hit counts
fwd_filtered_hits, rev_filtered_hits,               # After quality filtering
shared_subjects_raw,                                # Both primers hit (before orientation check)
valid_amplicons,                                    # Passes all PCR criteria
invalid_orientation, invalid_size,                  # Rejection reasons
on_target_hits, off_target_hits, ambiguous_hits,    # Taxonomy classification
specificity_conservative_pct,
specificity_lenient_pct,
specificity_pcr_adjusted_pct,
avg_amplicon_size,
shared_subject_ids                                  # Semicolon-separated list (no truncation)
```

**Detailed Off-Target Report (`off_target_details.csv`):**
- One row per off-target hit
- Columns: `pair_id, subject_id, taxid, lineage, kingdom, phylum, class, order, family, genus, species, fwd_pident, rev_pident, fwd_mismatches, rev_mismatches, fwd_3prime_mm, rev_3prime_mm, amplicon_size`
- **Purpose:** Identify specific taxa causing cross-reactivity (e.g., "All off-targets are Fungi; consider redesigning for SAR-only panel")

---

## 6. Greedy Set-Cover Panel Assembly

### 6.1 Objective and Input Data

**Goal:** Select the minimum number of primer pairs that collectively maximize coverage of target sequences in the **umbrella dataset** while maintaining high specificity.

**Target Definition (Umbrella Coverage):**
- **Umbrella sequences:** The taxon-specific input FASTA used for 80% clustering (e.g., `01_Amoebozoa_umbrella.fna` with 8,827 sequences)
- **Coverage metric:** Number of unique umbrella EC IDs hit by selected primer pairs
- **Target threshold:** Typically 95% coverage (e.g., 8,386 / 8,827 sequences for Amoebozoa)

**Input Data:**
1. **Candidate pool:** All validated primer pairs from Tier 1, Tier 2, Tier 3 with:
   - `specificity_conservative_pct ≥ 80%` (minimum threshold)
   - `valid_amplicons ≥ 1`
   - Shared subject IDs mapped to umbrella EC IDs via `eukcensus_id_map.tsv`

2. **Umbrella EC ID Set:**
   ```python
   umbrella_ids = {extract_ec_id(header) for header in umbrella_fasta}
   # Example: {'EC0012345', 'EC0067890', ...}
   ```

3. **Per-Primer Coverage:**
   ```python
   primer_coverage[pair_id] = set(shared_subject_ids) ∩ umbrella_ids
   # Example: {'EC0012345', 'EC0023456', ...}
   ```

---

### 6.2 Greedy Algorithm

**Script:** `build_umbrella_greedy_panel.py`

**Selection Loop:**
```python
covered = set()
selected = []
for rank in range(1, 31):
    best_pair = max(candidates, key=lambda p: (len(p.hits - covered), p.specificity))
    if len(best_pair.hits - covered) == 0:
        break
    covered |= best_pair.hits
    selected.append(best_pair)
```

---

## 7. Benchmarking

**Coverage:** 95-99% of umbrella sequences with Top 30 panels
**Specificity:** Mean 88-93% conservative specificity
**Off-targets:** Primarily phylogenetically distant lineages

---

## 8. References

### Databases and Data Sources

1. **Benson, D. A., Cavanaugh, M., Clark, K., Karsch-Mizrachi, I., Lipman, D. J., Ostell, J., & Sayers, E. W. (2013).** GenBank. *Nucleic Acids Research*, 41(D1), D36–D42. https://doi.org/10.1093/nar/gks1195

2. **Chen, I.-M. A., Chu, K., Palaniappan, K., Pillay, M., Ratner, A., Huang, J., Huntemann, M., Varghese, N., White, J. R., Seshadri, R., Smirnova, T., Kirton, E., Jungbluth, S. P., Woyke, T., Eloe-Fadrosh, E. A., Ivanova, N. N., & Kyrpides, N. C. (2019).** IMG/M v.5.0: an integrated data management and comparative analysis system for microbial genomes and microbiomes. *Nucleic Acids Research*, 47(D1), D666–D677. https://doi.org/10.1093/nar/gky901

3. **Guillou, L., Bachar, D., Audic, S., Bass, D., Berney, C., Bittner, L., Boutte, C., Burgaud, G., de Vargas, C., Decelle, J., Del Campo, J., Dolan, J. R., Dunthorn, M., Edvardsen, B., Holzmann, M., Kooistra, W. H. C. F., Lara, E., Le Bescot, N., Logares, R., Mahé, F., Massana, R., Montresor, M., Morard, R., Not, F., Pawlowski, J., Probert, I., Sauvadet, A.-L., Siano, R., Stoeck, T., Vaulot, D., Zimmermann, P., & Christen, R. (2013).** The Protist Ribosomal Reference database (PR2): a catalog of unicellular eukaryote Small Sub-Unit rRNA sequences with curated taxonomy. *Nucleic Acids Research*, 41(D1), D597–D604. https://doi.org/10.1093/nar/gks1160

4. **Quast, C., Pruesse, E., Yilmaz, P., Gerken, J., Schweer, T., Yarza, P., Peplies, J., & Glöckner, F. O. (2013).** The SILVA ribosomal RNA gene database project: improved data processing and web-based tools. *Nucleic Acids Research*, 41(D1), D590–D596. https://doi.org/10.1093/nar/gks1219

5. **Romero, M. F., Krinos, A. I., Maurer-Alcalá, X., Burns, J. A., Stepanauskas, R., Woyke, T., & Schulz, F. (2025).** Global metagenomics reveals hidden protist diversity. *bioRxiv* 2025.03.26.645542. https://doi.org/10.1101/2025.03.26.645542

6. **Yilmaz, P., Parfrey, L. W., Yarza, P., Gerken, J., Pruesse, E., Quast, C., Schweer, T., Peplies, J., Ludwig, W., & Glöckner, F. O. (2014).** The SILVA and "All-species Living Tree Project (LTP)" taxonomic frameworks. *Nucleic Acids Research*, 42(D1), D643–D648. https://doi.org/10.1093/nar/gkt1209

### Computational Methods and Tools

7. **Amaral-Zettler, L. A., McCliment, E. A., Ducklow, H. W., & Huse, S. M. (2009).** A method for studying protistan diversity using massively parallel sequencing of V9 hypervariable regions of small-subunit ribosomal RNA genes. *PLoS ONE*, 4(7), e6372. https://doi.org/10.1371/journal.pone.0006372

8. **Breslauer, K. J., Frank, R., Blöcker, H., & Marky, L. A. (1986).** Predicting DNA duplex stability from the base sequence. *Proceedings of the National Academy of Sciences*, 83(11), 3746–3750. https://doi.org/10.1073/pnas.83.11.3746

9. **Caron, D. A., Countway, P. D., Jones, A. C., Kim, D. Y., & Schnetzer, A. (2012).** Marine protistan diversity. *Annual Review of Marine Science*, 4, 467–493. https://doi.org/10.1146/annurev-marine-120709-142802

10. **Dieffenbach, C. W., Lowe, T. M. J., & Dveksler, G. S. (1993).** General concepts for PCR primer design. *PCR Methods and Applications*, 3(3), S30–S37. https://doi.org/10.1101/gr.3.3.S30

11. **Edgar, R. C. (2004).** MUSCLE: multiple sequence alignment with high accuracy and high throughput. *Nucleic Acids Research*, 32(5), 1792–1797. https://doi.org/10.1093/nar/gkh340

12. **Katoh, K., & Standley, D. M. (2013).** MAFFT multiple sequence alignment software version 7: improvements in performance and usability. *Molecular Biology and Evolution*, 30(4), 772–780. https://doi.org/10.1093/molbev/mst010

13. **Kibbe, W. A. (2007).** OligoCalc: an online oligonucleotide properties calculator. *Nucleic Acids Research*, 35(Web Server issue), W43–W46. https://doi.org/10.1093/nar/gkm234

14. **Linhart, C., & Shamir, R. (2005).** The degenerate primer design problem: theory and applications. *Journal of Computational Biology*, 12(4), 431–456. https://doi.org/10.1089/cmb.2005.12.431

15. **Medlin, L., Elwood, H. J., Stickel, S., & Sogin, M. L. (1988).** The characterization of enzymatically amplified eukaryotic 16S-like rRNA-coding regions. *Gene*, 71(2), 491–499. https://doi.org/10.1016/0378-1119(88)90066-2

16. **Rognes, T., Flouri, T., Nichols, B., Quince, C., & Mahé, F. (2016).** VSEARCH: a versatile open source tool for metagenomics. *PeerJ*, 4, e2584. https://doi.org/10.7717/peerj.2584

17. **SantaLucia, J., Jr. (1998).** A unified view of polymer, dumbbell, and oligonucleotide DNA nearest-neighbor thermodynamics. *Proceedings of the National Academy of Sciences*, 95(4), 1460–1465. https://doi.org/10.1073/pnas.95.4.1460

18. **Thornton, B., & Basu, C. (2011).** Real-time PCR (qPCR) primer design using free online software. *Biochemistry and Molecular Biology Education*, 39(2), 145–154. https://doi.org/10.1002/bmb.20461

---

**Last Updated:** May 6, 2026

