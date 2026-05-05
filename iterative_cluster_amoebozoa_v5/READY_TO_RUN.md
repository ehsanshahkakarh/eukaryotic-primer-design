# Amoebozoa v5 - READY TO RUN Parameter Sweep

**Status:** ✅ ALL SETUP COMPLETE  
**Date:** May 1, 2026

---

## 🎯 What We Have

### Complete Dataset
- **10,707** Amoebozoa sequences ≥1200bp (vs v4: 3,213)
- **859** multi-sequence cluster FASTA files (Tier 1)
- **16** taxonomy-grouped singleton files (Tier 2)
- **99.84%** coverage of full dataset (only 17 sequences lost as true singletons)

### Ready-to-Run Scripts
- ✅ `run_parameter_sweep_tmux.sh` - Master launcher (10 tmux windows)
- ✅ `src/run_bin_parameter_sweep.sh` - Worker script for each window
- ✅ `FULL_PIPELINE_TRACKER.md` - Complete documentation

---

## 🔧 Parameter Sweep Configuration

### Fixed Parameters
| Parameter | Value | Rationale |
|-----------|-------|-----------|
| **Amplicon length** | 1000-2000 bp | Long amplicons for better coverage |
| **Tm range** | 66-70°C | 4°C window for specificity |
| **Max degeneracy** | 3 positions | Control primer complexity |
| **Method** | MSA-based | Best for diverse clusters |

### Variable Parameter
- **Conservation:** 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8 (7 values)
- **Why full range?** Previous runs skipped 0.4 and 0.6, potentially missing optimal primers

### Total Workload
- **859 clusters** × **7 conservation values** = **6,013 total runs**
- Distributed across **10 tmux windows** (~601 runs per window)
- Estimated time: **25-45 hours** (parallelized)

---

## 🖥️ Tmux Window Distribution

| Window | Clusters | Range | Runs |
|--------|----------|-------|------|
| bin0 | 86 | cluster_0000 - cluster_0085 | 602 |
| bin1 | 86 | cluster_0086 - cluster_0171 | 602 |
| bin2 | 86 | cluster_0172 - cluster_0257 | 602 |
| bin3 | 86 | cluster_0258 - cluster_0343 | 602 |
| bin4 | 86 | cluster_0344 - cluster_0429 | 602 |
| bin5 | 86 | cluster_0430 - cluster_0515 | 602 |
| bin6 | 86 | cluster_0516 - cluster_0601 | 602 |
| bin7 | 86 | cluster_0602 - cluster_0687 | 602 |
| bin8 | 86 | cluster_0688 - cluster_0773 | 602 |
| bin9 | 85 | cluster_0774 - cluster_0858 | 595 |

---

## 🚀 How to Launch

### Step 1: Start the Parameter Sweep

```bash
cd /clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data/iterative_cluster_amoebozoa_v5

./run_parameter_sweep_tmux.sh
```

This will:
1. Create tmux session `amoebozoa_v5_sweep` with 10 windows
2. Each window runs `src/run_bin_parameter_sweep.sh` with its cluster range
3. All windows run in parallel

### Step 2: Monitor Progress

**Attach to tmux session:**
```bash
tmux attach -t amoebozoa_v5_sweep
```

**Switch between windows:**
- Press `Ctrl+b` then `0-9` (window number)

**Detach from session:**
- Press `Ctrl+b` then `d`

**Check logs (from outside tmux):**
```bash
tail -f results/sweep_logs/bin0.log
tail -f results/sweep_logs/bin*.log  # All bins
```

### Step 3: Check Status

**List running windows:**
```bash
tmux ls
```

**Check completion status:**
```bash
grep "Bin .* Complete" results/sweep_logs/bin*.log | wc -l
# Should show 10 when all windows are done
```

---

## 📁 Output Structure

```
results/parameter_sweep/
├── alignments/
│   ├── cluster_0000.aln.fasta
│   ├── cluster_0001.aln.fasta
│   └── ... (859 MSA files)
├── cons_0.2/
│   ├── cluster_0000/
│   │   ├── primers.csv
│   │   └── ppdesign.log
│   └── ... (859 clusters)
├── cons_0.3/
│   └── ... (859 clusters)
├── cons_0.4/
│   └── ... (859 clusters)
├── cons_0.5/
│   └── ... (859 clusters)
├── cons_0.6/
│   └── ... (859 clusters)
├── cons_0.7/
│   └── ... (859 clusters)
└── cons_0.8/
    └── ... (859 clusters)

results/sweep_logs/
├── bin0.log
├── bin1.log
├── ...
└── bin9.log
```

---

## 📊 What Happens Next

1. **MSA:** MAFFT runs once per cluster (859 alignments)
2. **Primer design:** ppdesign runs 7 times per cluster (6,013 runs)
3. **Results:** Primers saved in `cons_X.X/cluster_XXXX/primers.csv`
4. **Logs:** Progress tracked in `sweep_logs/binX.log`

### After Sweep Completes

1. **Consolidate results:** Collect all successful primer pairs
2. **BLAST validation:** Validate against EC database
3. **Greedy panel assembly:** Select optimal primer set
4. **Tier 2:** Run same sweep on 16 taxonomy groups
5. **Final panel:** Combine Tier 1 + Tier 2 primers

---

## 🔍 Key Differences from v4

| Aspect | v4 | v5 |
|--------|----|----|
| **Input sequences** | 3,213 | 10,707 (+233%) |
| **Clusters** | 532 | 859 (+61%) |
| **Conservation values** | 0.3, 0.5, 0.7 (3) | 0.2-0.8 (7) |
| **Missing cons values** | Skipped 0.4, 0.6 | **FULL RANGE** |
| **Singleton rescue** | None documented | **279/296 rescued** (94%) |
| **True singletons lost** | Unknown | **17 (0.16%)** |
| **Total coverage** | ~90% | **99.84%** |

---

## ⚠️ Important Notes

1. **Don't close terminal:** The tmux session will continue running even if you disconnect
2. **Monitor disk space:** Will generate ~50-100 GB of results
3. **Check logs regularly:** `tail -f results/sweep_logs/bin0.log`
4. **If a window crashes:** You can manually restart it (see troubleshooting below)

### Troubleshooting

**If a window fails or crashes:**
```bash
# Attach to session
tmux attach -t amoebozoa_v5_sweep

# Go to the failed window (e.g., bin 3)
# Press Ctrl+b then 3

# Manually restart
cd /clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data/iterative_cluster_amoebozoa_v5
./src/run_bin_parameter_sweep.sh 3 258 343
```

---

## ✅ Pre-Launch Checklist

- [x] 10,707 sequences extracted and verified
- [x] 859 cluster files created
- [x] 296 singletons grouped by taxonomy (16 files)
- [x] Parameter sweep scripts created
- [x] Tm smoke test completed (66-70°C confirmed)
- [x] Full pipeline tracker documented
- [ ] **READY TO LAUNCH** → Run `./run_parameter_sweep_tmux.sh`

---

**To launch now:**
```bash
./run_parameter_sweep_tmux.sh
```

**Good luck! 🚀**
