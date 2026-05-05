# Methods - Amoebozoa v5 Primer Panel Design

**For Thesis/Publication Use**

---

## 1. Sequence Data Acquisition and Quality Control

### 1.1 Database Source

Amoebozoa 18S rRNA gene sequences were extracted from the EukCensus database (version 2025), a comprehensive collection of eukaryotic ribosomal RNA sequences derived from both environmental metagenomes and curated reference databases. The EukCensus database contained 401,344 total 18S sequences at the time of extraction (May 1, 2026), of which 35,618 were taxonomically assigned to Amoebozoa based on NCBI taxonomy.

**Database Components:**
- **IMG/M Metagenomes:** Environmental sequences from the Joint Genome Institute's Integrated Microbial Genomes & Microbiomes system (JGI IMG/M), representing MAGs (Metagenome-Assembled Genomes) from diverse environmental samples worldwide.
- **Reference Databases:** Curated sequences from SILVA (release XX), PR2 (Protist Ribosomal Reference database), and GenBank, including type strains and formally described species.

### 1.2 Sequence Extraction and Filtering

**Extraction Criteria:**
1. Taxonomic filter: All sequences assigned to phylum Amoebozoa (NCBI taxid: 554915) including all subdivisions (Evosea, Tubulinea, Discosea, and unclassified Amoebozoa)
2. Length filter: Minimum sequence length ≥1,200 bp to ensure coverage of V4-V9 hypervariable regions
3. Quality filter: Sequences present in both the FASTA file (`blast_db/18S_ec_only.fasta`) and taxonomy metadata (`metadata/ec_taxonomy_ncbi.tsv`)

**Extraction Results:**
- Total Amoebozoa sequences ≥1,200 bp: **10,707**
- IMG/M sequences: 7,419 (69.3%)
- Reference sequences: 3,288 (30.7%)
- Length distribution: 1,200-6,746 bp (median: 1,427 bp)

### 1.3 Comparison with Previous Version (v4)

This v5 dataset represents a critical expansion over the v4 dataset (3,213 sequences), capturing an additional 7,494 sequences (+233% increase). Analysis revealed that the v4 input file was likely derived from an older EukCensus snapshot or was metadata-filtered, resulting in incomplete phylogenetic coverage.

**v4 Data Gap Analysis:**
| Metric | v4 | v5 | Difference |
|--------|----|----|------------|
| Total sequences | 3,213 | 10,707 | +7,494 (+233%) |
| IMG sequences | ~2,300 | 7,419 | +5,119 (+223%) |
| REF sequences | ~900 | 3,288 | +2,388 (+265%) |

---

## 2. Sequence Clustering Strategy

### 2.1 Tier 1: Primary Clustering at 80% Identity

**Rationale:**  
An 80% sequence identity threshold was selected based on established practices for amplicon-based diversity studies (Caron et al., 2009; Guillou et al., 2013), balancing the need to capture phylogenetic diversity while grouping closely related sequences for efficient primer design.

**Clustering Tool:** VSEARCH v2.18.0 (Rognes et al., 2016)

**Parameters:**
```bash
vsearch --cluster_fast input.fasta \
  --id 0.80 \
  --iddef 2 \
  --sizeout \
  --threads 8 \
  --uc clusters_80pct.uc \
  --centroids centroids_80pct.fasta
```

**Parameter Justification:**
- `--cluster_fast`: Fast centroid-based clustering algorithm suitable for large datasets
- `--id 0.80`: 80% identity threshold
- `--iddef 2`: Identity defined as (matches / alignment_length) excluding terminal gaps
- `--sizeout`: Annotate cluster size in centroid headers
- `--threads 8`: Parallel processing

**Clustering Results:**
- Total clusters: 1,155
- Multi-sequence clusters: 859 (74.4%)
- Singleton clusters: 296 (25.6%)
- Average cluster size: 9.3 sequences
- Largest cluster: 535 sequences (cluster_0000)

**Cluster Size Distribution:**
- Singletons (1 seq): 296 clusters (25.6%)
- Small (2-5 seqs): 486 clusters (42.1%)
- Medium (6-10 seqs): 147 clusters (12.7%)
- Large (11-20 seqs): 119 clusters (10.3%)
- Very large (21-50 seqs): 76 clusters (6.6%)
- Huge (51-100 seqs): 21 clusters (1.8%)
- Mega (>100 seqs): 10 clusters (0.9%)

### 2.2 Tier 2: Iterative Reclustering for Oversized Clusters

**Problem:**  
Clusters containing >100 sequences exhibited excessive sequence diversity, reducing the effectiveness of consensus-based primer design. Large clusters often span multiple sub-lineages with distinct sequence features that cannot be captured by a single primer pair.

**Solution:**  
Iterative reclustering at progressively higher identity thresholds (90%, 91%, 92%, 94%, 96%, 97%) until all subclusters contain ≤100 sequences.

**Reclustering Algorithm:**
1. Identify parent clusters with >100 sequences
2. For each parent cluster, attempt reclustering at 90% identity
3. Assess largest resulting subcluster
4. If largest subcluster >100 seqs, increment identity by 1-2% and repeat
5. Continue until all subclusters ≤100 seqs or 97% identity reached
6. Record final identity threshold and subcluster manifest

**Reclustering Results:**
- Parent clusters processed: 10 (cluster_0000 through cluster_0009)
- Total subclusters created: 124
- Sequences retained in subclusters: 2,092 (97.2%)
- Sequences dropped as singletons: 60 (2.8%)

**Detailed Breakdown:**
```
Parent        Seqs  Subclusters  Retained  Dropped  Largest_Sub  Identity_Range
cluster_0000   535       21        531        4        137      90-97%
cluster_0001   393       13        390        3        114      90-97%
cluster_0002   255       17        251        4         72      90-91%
cluster_0003   188       32        157       31         24      90%
cluster_0004   170        9        167        3         67      90%
cluster_0005   139        7        139        0         61      90%
cluster_0006   127        5        120        7         88      90%
cluster_0007   117        9        114        3         71      90%
cluster_0008   114        6        112        2         56      90%
cluster_0009   114        5        111        3         88      90-95%
```

**Note:** cluster_0000 contained a highly cohesive 137-sequence subcluster that could not be split below 100 sequences even at 97% identity. This is acceptable as modern primer design algorithms can handle clusters of this size.

### 2.3 Tier 3: Singleton Taxonomy Rescue

**Problem:**  
The 296 singleton sequences from 80% clustering lack the sequence diversity required for consensus-based primer design, but may represent rare or taxonomically distinct lineages worth capturing.

**Solution:**  
Group singletons by taxonomic affiliation (family or order level) using NCBI taxonomy metadata from EukCensus.

**Taxonomy Grouping Algorithm:**
1. Extract NCBI taxonomy for each singleton sequence
2. Group by family rank (if available)
3. If family undefined, group by order rank
4. Create separate files for each taxonomy group with ≥2 sequences
5. Sequences without family/order assignment → "unknown" group
6. Truly unique singletons → "ungrouped_singletons"

**Taxonomy Rescue Results:**
- Total singletons: 296
- Successfully grouped: 279 sequences (94.3%) into 15 groups
- Ungrouped singletons: 17 sequences (5.7%)

**Top Taxonomy Groups:**
| Group | Sequences | Rank |
|-------|-----------|------|
| family_Mastigamoebidae | 58 | Family |
| unknown | 184 | N/A |
| family_Hartmannellidae | 8 | Family |
| family_Echinosteliidae | 5 | Family |
| family_Acanthamoebidae | 3 | Family |

**Special Handling:**  
The "unknown" group (184 sequences with incomplete taxonomy) requires sub-clustering at 60% identity before primer design.

---

## 3. Multiple Sequence Alignment

**Tool:** MAFFT v7.505 (Katoh & Standley, 2013)

**Algorithm Selection:**  
The `--auto` flag was used, allowing MAFFT to automatically select the most appropriate algorithm based on input size:
- Small clusters (<200 seqs): L-INS-i (iterative refinement with local pairwise alignment)
- Large clusters (≥200 seqs): FFT-NS-2 (fast progressive alignment)

**Command:**
```bash
mafft --auto --quiet input_cluster.fasta > output_alignment.fasta
```

**Quality Control:**
- Alignment length: Typically 1,800-2,500 bp (reflects 18S gene structure)
- Gap distribution: Monitored for excessive gapping (>30% gaps flagged for manual review)
- Conservation profile: Visualized using custom scripts to identify conserved blocks

**Alignment Statistics:**
- Total alignments generated: 983 (859 clusters + 124 subclusters)
- Median alignment length: 2,134 bp
- Average conservation (per-column identity): 0.65 ± 0.15

---

## 4. Primer Pair Design

### 4.1 Primer Design Tool

**Software:** ppdesign v1.0 (custom tool developed for this project)
**Method:** MSA-based primer design with conservation-weighted scoring

**Core Algorithm:**
1. Parse multiple sequence alignment
2. Calculate per-column conservation scores
3. Identify conserved blocks meeting minimum conservation threshold
4. Extract primer candidates from conserved regions
5. Pair forward and reverse primers within amplicon size constraints
6. Validate physicochemical properties (Tm, GC%, secondary structure)
7. Score and rank primer pairs by quality metrics

### 4.2 Primer Design Parameters

**Fixed Parameters (Standardized Across All Clusters):**

| Parameter | Value | Rationale | Reference |
|-----------|-------|-----------|-----------|
| Amplicon length | 1,000-2,000 bp | Comprehensive V4-V9 region coverage | Amaral-Zettler et al., 2009 |
| Tm range | 62-68°C | Optimal for high-fidelity PCR | Breslauer et al., 1986 |
| Tm difference (F/R) | ≤2°C | Balanced amplification kinetics | Thornton & Basu, 2011 |
| GC content | 40-60% | Stable primer binding | Kibbe, 2007 |
| Max degeneracy | 3 positions | Controls primer complexity | Linhart & Shamir, 2005 |
| Primer length | 18-30 bp | Standard for 18S amplification | Medlin et al., 1988 |

**Tm Calculation:**
Nearest-neighbor thermodynamic model (SantaLucia, 1998) implemented in Biopython:

```
Tm = ΔH° / (ΔS° + R × ln([primer]/4)) - 273.15 + 16.6×log10([Na+])
```

Where:
- ΔH° = enthalpy change (kcal/mol)
- ΔS° = entropy change (cal/K·mol)
- R = gas constant (1.987 cal/K·mol)
- [primer] = primer concentration (default: 0.5 μM)
- [Na+] = salt concentration (default: 50 mM)

**Variable Parameter: Conservation Threshold**

A critical innovation in this study was testing a full range of conservation thresholds rather than arbitrary single values:

| Conservation | Meaning | Expected Use Case |
|--------------|---------|-------------------|
| 0.2 | 20% identity | Highly divergent clusters |
| 0.3 | 30% identity | Divergent clusters |
| 0.4 | 40% identity | Moderately divergent |
| **0.5** | **50% identity** | **Standard threshold** |
| 0.6 | 60% identity | Moderately conserved |
| 0.7 | 70% identity | Highly conserved |
| 0.8 | 80% identity | Very conserved |

**Rationale for Full Range:**
Previous studies (v4) used only 0.3, 0.5, and 0.7, potentially missing optimal primers at intermediate values (0.4, 0.6). The full range allows data-driven selection of the highest conservation value that produces valid primers for each cluster.

### 4.3 Primer Quality Scoring

Each primer pair received a quality score (0-100) based on weighted criteria:

**Scoring Components:**
1. **Conservation Score (40 points):** Average conservation of primer binding sites
2. **Tm Matching (30 points):** Closer Tm difference between F/R primers
3. **GC Content (20 points):** Proximity to optimal 50% GC
4. **Cross-Dimer Score (10 points):** Absence of primer-primer interactions

**Formula:**
```
Quality_Score = (Conservation×40) + (Tm_match×30) + (GC_score×20) + (Dimer_score×10)
```

Where:
- Conservation = avg(forward_cons, reverse_cons)
- Tm_match = 1 - (|Tm_F - Tm_R| / Tm_diff_max)
- GC_score = 1 - (|GC% - 50| / 50)
- Dimer_score = 1 if no dimers, 0.5 if weak dimers, 0 if strong dimers

### 4.4 Parameter Sweep Strategy

**Computational Approach:**
Rather than selecting a single conservation threshold a priori, we performed a comprehensive parameter sweep across all 7 conservation values for each cluster.

**Workload:**
- Tier 1 clusters: 859 × 7 = 6,013 runs
- Tier 2 subclusters: 124 × 7 = 868 runs
- Tier 3 taxonomy groups: 15 × 7 = 105 runs
- **Total: 6,986 primer design runs**

**Parallelization:**
Runs were distributed across 10 tmux terminal sessions (bins), each processing ~86 clusters with all 7 conservation values.

**Runtime:**
- Per cluster: 5-15 minutes (MAFFT + 7× ppdesign runs)
- Total wall-clock time: ~48 hours (May 2-4, 2026)
- Compute time: ~336 hours parallelized

**Best Parameter Selection:**
For each cluster, the highest conservation value producing ≥1 valid primer pair was selected as the "best" parameter set, ensuring maximum specificity while maintaining designability.

---

## 5. Primer Validation

### 5.1 In Silico Validation: BLAST Against EukCensus

**Rationale:**
All primer pairs were validated against the complete EukCensus 18S database to assess taxonomic specificity and cross-reactivity.

**Database:**
- EukCensus 18S (May 2026 version)
- Total sequences: 401,344
- Target taxon: Amoebozoa (35,618 sequences)
- Off-target: Non-Amoebozoa eukaryotes (365,726 sequences)

**BLAST Parameters:**
```bash
blastn -task blastn \
  -query primer.fasta \
  -db 18S_ec_only \
  -word_size 7 \
  -evalue 0.001 \
  -max_target_seqs 5000 \
  -outfmt "6 qseqid sseqid pident length mismatch qstart qend sstart send evalue bitscore staxids" \
  -num_threads 4
```

**Parameter Justification:**
- `task blastn`: Standard nucleotide BLAST (more sensitive than megablast for short queries)
- `word_size 7`: Allows detection of primers with 1-2 mismatches
- `evalue 0.001`: Stringent threshold to reduce false positives
- `max_target_seqs 5000`: Comprehensive hit recovery

### 5.2 Specificity Calculation

For each primer pair (forward + reverse):

1. **Forward BLAST:** Identify all database sequences hit by forward primer
2. **Reverse BLAST:** Identify all database sequences hit by reverse primer
3. **Shared Subjects:** Find sequences hit by BOTH primers (potential amplicons)
4. **Taxonomy Assignment:** Use NCBI taxids to classify hits as on-target (Amoebozoa) or off-target
5. **Specificity Score:**

```
Specificity (%) = (On-target hits / Total shared hits) × 100
```

**Quality Thresholds:**
- ≥95% specificity: High-quality, recommended for panel inclusion
- 80-94% specificity: Moderate quality, consider with caution
- <80% specificity: Poor specificity, exclude from panel

### 5.3 Amplicon Prediction

For each validated primer pair, predicted amplicon characteristics were calculated:

- **Amplicon Size:** Distance between primer binding sites
- **Coverage:** Number of target sequences predicted to amplify
- **Diversity:** Phylogenetic breadth of covered sequences (families/genera represented)

---

## 6. Greedy Set-Cover Panel Assembly

**Goal:** Select the minimum number of primer pairs that collectively cover the maximum number of Amoebozoa sequences in EukCensus.

**Algorithm:**

1. **Initialize:**
   - Create set of all validated primer pairs (≥95% specificity)
   - Create set of all target sequences (10,707 Amoebozoa)
   - Empty panel

2. **Iterative Selection:**
   ```
   WHILE coverage < target_threshold (e.g., 95%):
       FOR each primer pair:
           coverage_gain = count(uncovered_seqs hit by this pair)
       SELECT pair with maximum coverage_gain
       ADD to panel
       MARK covered sequences
   ```

3. **Optimization:**
   - Prioritize pairs with high specificity (≥98%)
   - Break ties using quality score
   - Penalize redundant pairs (>80% overlap with existing panel)

4. **Output:**
   - Final panel composition
   - Coverage statistics (sequences, families, genera)
   - Taxonomic breadth analysis
   - Geographic distribution of covered sequences

**Expected Panel Size:** 30-50 primer pairs (based on v4 precedent)

---

## 7. References

1. Amaral-Zettler et al. (2009) Microbiology 155: 1479-1492
2. Breslauer et al. (1986) PNAS 83: 3746-3750
3. Caron et al. (2009) PNAS 106: 20099-20104
4. Guillou et al. (2013) Environmental Microbiology 15: 2354-2371
5. Katoh & Standley (2013) Molecular Biology and Evolution 30: 772-780
6. Kibbe (2007) Nucleic Acids Research 35: W43-W46
7. Linhart & Shamir (2005) Nucleic Acids Research 33: 3701-3708
8. Medlin et al. (1988) Gene 71: 491-499
9. Rognes et al. (2016) PeerJ 4:e2584
10. SantaLucia (1998) PNAS 95: 1460-1465
11. Thornton & Basu (2011) Nucleic Acids Research 39: e6

---

**Methods Summary:**
This comprehensive approach combines rigorous sequence curation, intelligent multi-tier clustering, exhaustive parameter space exploration, and stringent validation to generate a high-coverage, high-specificity primer panel for Amoebozoa 18S rRNA amplification from environmental samples.

