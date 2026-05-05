# Thesis Organization Guide - Amoebozoa v5 Primer Panel

**How to Use These Documents for Your Thesis**

---

## Document Map

This directory contains comprehensive documentation for the Amoebozoa v5 primer panel design project, organized for thesis/publication use:

### **1. PROJECT_COMPREHENSIVE_SUMMARY.md**
**Purpose:** Executive summary and project overview  
**Use in Thesis:** Introduction, Project Rationale section  
**Key Content:**
- Dataset description and v4 vs v5 comparison
- Three-tier clustering strategy overview
- Parameter sweep approach
- Expected outcomes

**Suggested Thesis Sections:**
- Chapter 1: Introduction → Dataset description
- Chapter 2: Background → Problem statement (v4 data gap)

---

### **2. METHODS_DETAILED.md**
**Purpose:** Complete methodological documentation  
**Use in Thesis:** Materials & Methods chapter  
**Key Content:**
- Sequence acquisition and quality control
- Multi-tier clustering algorithms with parameters
- MAFFT alignment protocol
- ppdesign primer design with full parameter space
- BLAST validation methodology
- Greedy set-cover panel assembly

**Suggested Thesis Sections:**
- Chapter 3: Materials & Methods (entire chapter)
- Subsections:
  - 3.1 Data Acquisition
  - 3.2 Sequence Clustering
  - 3.3 Multiple Sequence Alignment
  - 3.4 Primer Design
  - 3.5 Validation
  - 3.6 Panel Assembly

**Figures to Generate:**
- Figure 3.1: Pipeline flowchart
- Figure 3.2: Multi-tier clustering schematic
- Figure 3.3: Parameter space exploration heatmap

---

### **3. RESULTS_ANALYSIS.md**
**Purpose:** Quantitative results with tables and figures  
**Use in Thesis:** Results chapter  
**Key Content:**
- Dataset characteristics (Table 1-2)
- Clustering outcomes (Table 3-5, Figure 1)
- Primer design success rates (Table 6-7, Figure 2)
- Validation metrics (Table 8 - to be completed)
- Final panel composition (Table 9-11 - to be completed)
- Computational performance (Table 12)

**Suggested Thesis Sections:**
- Chapter 4: Results (entire chapter)
- Subsections:
  - 4.1 Dataset Completeness
  - 4.2 Clustering Efficiency
  - 4.3 Primer Design Outcomes
  - 4.4 Validation Results
  - 4.5 Final Panel Characteristics
  - 4.6 Computational Performance

**Figures to Generate:**
- Figure 4.1: Cluster size distribution histogram
- Figure 4.2: Conservation vs success rate plot
- Figure 4.3: Specificity distribution violin plot
- Figure 4.4: Coverage map (phylogenetic tree + panel coverage)

---

### **4. DISCUSSION_CONTEXT.md**
**Purpose:** Scientific interpretation and broader implications  
**Use in Thesis:** Discussion chapter  
**Key Content:**
- Significance of findings
- Methodological innovations (multi-tier clustering, parameter exploration)
- Comparison with existing approaches
- Ecological and evolutionary implications
- Technical considerations and limitations
- Future directions

**Suggested Thesis Sections:**
- Chapter 5: Discussion (entire chapter)
- Subsections:
  - 5.1 Advancing Amoebozoa Detection
  - 5.2 Methodological Innovation
  - 5.3 Comparison with Existing Primers
  - 5.4 Ecological Implications
  - 5.5 Limitations
  - 5.6 Future Work

**Integration Points:**
- Connect Results (Chapter 4) to broader ecological/evolutionary context
- Address potential criticisms and limitations
- Propose follow-up experiments

---

### **5. REFERENCES_BIBLIOGRAPHY.md**
**Purpose:** Comprehensive citation list  
**Use in Thesis:** References section  
**Key Content:**
- 25 primary citations (primer design, algorithms, databases)
- 5 additional reading (background)
- Software/tool citations
- Database repository links

**Suggested Thesis Sections:**
- References (end of thesis)
- Ensure all in-text citations link to this bibliography
- Add institution-specific formatting (APA, Harvard, etc.)

**To Expand:**
- Add your institution's required citations
- Include any field-specific reviews
- Cite any methodological variations you explored

---

### **6. V5_STATUS.md, FULL_PIPELINE_TRACKER.md, READY_TO_RUN.md**
**Purpose:** Project management and progress tracking  
**Use in Thesis:** Appendices (optional)  
**Key Content:**
- Real-time project status
- Pipeline execution logs
- Troubleshooting notes

**Suggested Thesis Sections:**
- Appendix A: Project Timeline
- Appendix B: Computational Pipeline Logs

---

## Thesis Structure Recommendation

```
THESIS OUTLINE
├── Abstract (300-500 words)
│   ├── Background (1-2 sentences)
│   ├── Methods (2-3 sentences)
│   ├── Results (2-3 sentences)
│   └── Conclusion (1-2 sentences)
│
├── Chapter 1: Introduction (5-8 pages)
│   ├── 1.1 Amoebozoa in Ecosystems
│   ├── 1.2 Molecular Detection Methods
│   ├── 1.3 Limitations of Existing Primers
│   ├── 1.4 Research Objectives
│   └── Sources: PROJECT_COMPREHENSIVE_SUMMARY.md + Literature
│
├── Chapter 2: Background (8-12 pages)
│   ├── 2.1 18S rRNA as a Phylogenetic Marker
│   ├── 2.2 Primer Design Principles
│   ├── 2.3 EukCensus Database
│   ├── 2.4 Previous Amoebozoa Primer Studies
│   └── Sources: DISCUSSION_CONTEXT.md + Literature
│
├── Chapter 3: Materials & Methods (10-15 pages)
│   ├── 3.1 Data Acquisition
│   ├── 3.2 Sequence Clustering
│   ├── 3.3 Multiple Sequence Alignment
│   ├── 3.4 Primer Design
│   ├── 3.5 Validation
│   ├── 3.6 Panel Assembly
│   └── Source: METHODS_DETAILED.md (direct copy with figures)
│
├── Chapter 4: Results (12-18 pages)
│   ├── 4.1 Dataset Characteristics
│   ├── 4.2 Clustering Outcomes
│   ├── 4.3 Primer Design Success
│   ├── 4.4 Validation Metrics
│   ├── 4.5 Final Panel
│   └── Source: RESULTS_ANALYSIS.md (direct copy with tables/figures)
│
├── Chapter 5: Discussion (10-15 pages)
│   ├── 5.1 Key Findings
│   ├── 5.2 Methodological Advances
│   ├── 5.3 Comparison with Existing Work
│   ├── 5.4 Ecological Implications
│   ├── 5.5 Limitations
│   ├── 5.6 Future Directions
│   └── Source: DISCUSSION_CONTEXT.md
│
├── Chapter 6: Conclusion (2-4 pages)
│   ├── 6.1 Summary of Achievements
│   ├── 6.2 Broader Impact
│   └── 6.3 Closing Remarks
│
├── References
│   └── Source: REFERENCES_BIBLIOGRAPHY.md (format per institution)
│
└── Appendices
    ├── Appendix A: Supplementary Tables
    ├── Appendix B: Supplementary Figures
    ├── Appendix C: Code Repository
    └── Appendix D: Data Availability
```

**Estimated Total Length:** 55-80 pages (excluding appendices)

---

## Figures and Tables to Prepare

### **Figures**

1. **Figure 1.1:** Amoebozoa phylogenetic tree with major lineages
2. **Figure 2.1:** EukCensus database composition
3. **Figure 3.1:** Bioinformatics pipeline flowchart
4. **Figure 3.2:** Multi-tier clustering schematic
5. **Figure 3.3:** Parameter space exploration heatmap
6. **Figure 4.1:** Cluster size distribution histogram
7. **Figure 4.2:** Conservation vs success rate scatter plot
8. **Figure 4.3:** Specificity distribution box/violin plot
9. **Figure 4.4:** Phylogenetic tree with panel coverage overlay
10. **Figure 4.5:** Geographic distribution of covered sequences (world map)
11. **Figure 5.1:** Comparison of this panel vs. existing primers (bar chart)

### **Tables**

1. **Table 1.1:** Summary of existing Amoebozoa primer studies
2. **Table 3.1:** Clustering parameters and justifications
3. **Table 3.2:** Primer design parameters
4. **Table 4.1:** Dataset composition (from RESULTS_ANALYSIS.md Table 1)
5. **Table 4.2:** v4 vs v5 comparison (from RESULTS_ANALYSIS.md Table 2)
6. **Table 4.3:** Cluster size distribution (from RESULTS_ANALYSIS.md Table 3)
7. **Table 4.4:** Reclustering efficiency (from RESULTS_ANALYSIS.md Table 4)
8. **Table 4.5:** Primer success rates (from RESULTS_ANALYSIS.md Table 6)
9. **Table 4.6:** Final panel composition (from RESULTS_ANALYSIS.md Table 9)
10. **Table 5.1:** Comparison with published primers (from RESULTS_ANALYSIS.md Table 11)

---

## Writing Tips

### **Use Active Voice Where Appropriate**
- ❌ "The sequences were extracted from EukCensus"
- ✅ "We extracted sequences from EukCensus"

### **Be Specific with Numbers**
- ❌ "A large number of sequences"
- ✅ "10,707 sequences (69.3% from metagenomes)"

### **Link Sections Explicitly**
- "As described in Section 3.2, we used VSEARCH for clustering..."
- "These results (Figure 4.2) demonstrate that..."

### **Acknowledge Limitations Honestly**
- "This approach assumes EukCensus database completeness, which may underestimate rare lineages"
- "Empirical PCR validation is needed to confirm in silico predictions"

### **Cite Figures and Tables**
- Every figure and table must be referenced in text
- Introduce before showing: "The cluster size distribution (Figure 4.1) shows..."

---

## Timeline Suggestion

| Week | Task | Output |
|------|------|--------|
| 1-2 | Complete validation, generate panel | Final results for Tables 8-11 |
| 3-4 | Write Methods chapter | Chapter 3 draft |
| 5-6 | Write Results chapter | Chapter 4 draft + all figures |
| 7-8 | Write Discussion chapter | Chapter 5 draft |
| 9 | Write Introduction & Conclusion | Chapters 1 & 6 drafts |
| 10 | Revise all chapters | Full thesis draft |
| 11 | Format figures/tables, references | Camera-ready version |
| 12 | Final proofreading, committee review | Submission-ready thesis |

**Total: ~3 months** (assuming validation completes in 1-2 weeks)

---

## Additional Resources Needed

1. **Phylogenetic Tree:** Generate maximum-likelihood tree from cluster centroids using IQ-TREE or RAxML
2. **Geographic Map:** Extract IMG sample metadata for world map visualization
3. **Code Repository:** Upload all scripts to GitHub/GitLab for reproducibility
4. **Raw Data:** Prepare data deposit for Zenodo/Dryad (FASTA files, primer tables, validation results)

---

**Questions? Refer to:**
- PROJECT_COMPREHENSIVE_SUMMARY.md for big-picture context
- METHODS_DETAILED.md for protocol details
- RESULTS_ANALYSIS.md for data/statistics
- DISCUSSION_CONTEXT.md for interpretation

**Good luck with your thesis! 🎓**
