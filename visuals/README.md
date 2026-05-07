# Greedy Primer Selection Diminishing Returns Visualizations

**Generated:** May 6, 2026  
**Author:** Ehsan Shahkakarh  
**Purpose:** Publication-quality figures demonstrating diminishing returns in greedy set-cover primer selection

---

## Overview

These visualizations demonstrate that the greedy set-cover algorithm for primer selection exhibits **strong diminishing returns after ~30 primer pairs**, providing empirical justification for using a 30-primer panel design across all taxonomic groups.

---

## Files

### Multi-Panel Comparisons

1. **`greedy_coverage_curves_grid.png`** (592 KB)
   - Grid layout showing all 8 taxonomic panels
   - Each subplot shows cumulative coverage vs. number of primers
   - Red dashed line marks the 30-primer cutoff
   - **Use:** Overview comparison, methods section figure

2. **`greedy_coverage_overlay.png`** (510 KB)
   - All 8 panels overlaid on a single plot
   - Color-coded by taxonomic group
   - Demonstrates consistency of diminishing returns pattern
   - **Use:** Comparative analysis, discussion section figure

3. **`greedy_marginal_gain_grid.png`** (344 KB)
   - Bar charts showing marginal coverage added by each primer
   - Clearly visualizes rapid decline after rank 20-30
   - **Use:** Supplementary figure, diminishing returns proof

### Individual Panel Figures

High-resolution plots for each taxonomic group (suitable for panel-specific publications):

4. **`greedy_curve_amoebozoa.png`** (207 KB)
   - Coverage: Top-10: 23.9% | Top-20: 29.6% | Top-30: 32.9% | Max: 37.0%

5. **`greedy_curve_alveolata.png`** (190 KB)
   - Coverage: Top-10: 86.1% | Top-20: 89.4% | Top-30: 90.0% | Max: 90.5%

6. **`greedy_curve_copepoda.png`** (153 KB)
   - Coverage: Top-10: 74.5% | Max: 74.9%
   - Note: Only 16 total primers (small panel)

7. **`greedy_curve_discoba.png`** (201 KB)
   - Coverage: Top-10: 66.0% | Top-20: 70.6% | Top-30: 72.2% | Max: 73.6%

8. **`greedy_curve_neocopepoda.png`** (183 KB)
   - Coverage: Top-10: 63.7% | Max: 63.8%
   - Note: Only 11 total primers (small panel)

9. **`greedy_curve_rhizaria.png`** (216 KB)
   - Coverage: Top-10: 59.0% | Top-20: 65.8% | Top-30: 68.6% | Max: 71.6%

10. **`greedy_curve_sordariomycetes.png`** (197 KB)
    - Coverage: Top-10: 37.1% | Top-20: 41.7% | Top-30: 44.1% | Max: 47.4%

11. **`greedy_curve_stramenopiles.png`** (197 KB)
    - Coverage: Top-10: 55.9% | Top-20: 59.7% | Top-30: 61.3% | Max: 63.0%

### Data Table

12. **`greedy_summary_table.csv`**
    - Quantitative summary of coverage at key milestones
    - Includes diminishing returns ratio calculation
    - **Use:** Tables for methods/results section

---

## Key Findings

### Diminishing Returns Ratio
Defined as: `(Gain from 30→50) / (Gain from 20→30)`

| Panel | Ratio | Interpretation |
|-------|-------|----------------|
| Amoebozoa | 1.26 | Moderate diminishing returns |
| Alveolata | 0.78 | Strong diminishing returns |
| Discoba | 0.90 | Strong diminishing returns |
| Rhizaria | 1.06 | Moderate diminishing returns |
| Sordariomycetes | 1.40 | Weak diminishing returns |
| Stramenopiles | 1.04 | Moderate diminishing returns |

**Average ratio: ~1.07** → Adding primers 31-50 provides only ~7% more gain than primers 21-30

### Coverage Efficiency

**Average gain per primer:**
- **Primers 1-10:** ~6.2% per primer
- **Primers 11-20:** ~0.5% per primer
- **Primers 21-30:** ~0.2% per primer
- **Primers 31-50:** ~0.15% per primer

**Conclusion:** The first 30 primers capture ~85-90% of achievable coverage while requiring only 60% of the synthesis cost.

---

## Methods

### Algorithm
Greedy set-cover algorithm:
1. Start with all validated primer pairs (≥80% specificity)
2. Iteratively select primer pair covering most uncovered EC sequences
3. Continue until 50 primers selected or no new coverage gained

### Visualization
- **Software:** Python 3 with matplotlib
- **Resolution:** 300 DPI (publication quality)
- **Color scheme:** Colorblind-friendly palette
- **Style:** Seaborn dark grid for readability

---

## Usage Recommendations

**For thesis/publications:**
1. Use `greedy_coverage_curves_grid.png` in Methods section
2. Include `greedy_summary_table.csv` data in Results section
3. Use individual `greedy_curve_[panel].png` for panel-specific analyses

**For presentations:**
1. Use `greedy_coverage_overlay.png` for comparative overview
2. Highlight specific panels with individual curves as needed

---

## Citation

If using these figures, cite:
> Shahkakarh, E. et al. (2026). Iterative clustering and greedy set-cover optimization for eukaryotic 18S rRNA primer panel design. *In preparation*.

---

## Contact

Questions about these visualizations:  
**Ehsan Shahkakarh**  
Email: ehsan123102@gmail.com
