# Amoebozoa v5 - Time Estimate

**Started:** May 1, 2026 at 18:01:47 PDT  
**Session:** `amoebozoa_v5_sweep` (10 tmux windows running)

---

## 📊 Workload Breakdown

### Total Runs
- **859 clusters** × **7 conservation values** = **6,013 total runs**
- Distributed across **10 tmux windows** running in parallel

### Per-Window Workload
| Window | Clusters | Conservation Tests | Total Runs |
|--------|----------|-------------------|------------|
| bin0-8 | 86 each | 7 each | 602 each |
| bin9 | 85 | 7 | 595 |

---

## ⏱️ Time Per Run Estimate

Based on typical primer design pipeline performance:

### Step 1: MAFFT Alignment (once per cluster)
- **Small cluster** (2-10 seqs): ~10-30 seconds
- **Medium cluster** (11-50 seqs): ~30-90 seconds  
- **Large cluster** (51-200 seqs): ~1-5 minutes
- **Very large cluster** (200+ seqs): ~5-15 minutes

**Average per cluster:** ~2-3 minutes

### Step 2: ppdesign (7 times per cluster, one per conservation value)
- **Each run:** ~30-120 seconds
- **All 7 conservation values:** ~5-10 minutes per cluster

### Combined Time Per Cluster
**MAFFT + 7 × ppdesign:** ~7-13 minutes per cluster

---

## 🕐 Total Time Estimate

### Conservative Estimate (slower clusters)
- **Per cluster:** 13 minutes
- **Per window:** 86 clusters × 13 min = 1,118 minutes = **~18.6 hours**
- **Parallelized across 10 windows:** **~18.6 hours**

### Optimistic Estimate (faster clusters)
- **Per cluster:** 7 minutes
- **Per window:** 86 clusters × 7 min = 602 minutes = **~10 hours**
- **Parallelized across 10 windows:** **~10 hours**

### Realistic Estimate (mixed cluster sizes)
- **Average per cluster:** 10 minutes
- **Per window:** 86 clusters × 10 min = 860 minutes = **~14.3 hours**
- **Parallelized across 10 windows:** **~14-15 hours**

---

## 📅 Expected Completion

**Start time:** May 1, 2026 at 18:01 PDT (6:01 PM)

**Estimated completion times:**
- **Optimistic:** May 2, 2026 at ~4:00 AM PDT (10 hours)
- **Realistic:** May 2, 2026 at ~8:00 AM PDT (14 hours)
- **Conservative:** May 2, 2026 at ~12:30 PM PDT (18.5 hours)

**Most likely:** **May 2, 2026 at 8-10 AM PDT** (14-16 hours)

---

## 🎯 Progress Milestones

### 25% Complete (~3.5 hours)
- Each window should be on cluster ~21 (out of 86)
- Expected by: **May 1 at 9:30 PM PDT**

### 50% Complete (~7 hours)
- Each window should be on cluster ~43 (out of 86)
- Expected by: **May 2 at 1:00 AM PDT**

### 75% Complete (~10.5 hours)
- Each window should be on cluster ~64 (out of 86)
- Expected by: **May 2 at 4:30 AM PDT**

### 100% Complete (~14 hours)
- All windows finish their last clusters
- Expected by: **May 2 at 8:00 AM PDT**

---

## 📈 How to Monitor Progress

### Check Overall Status
```bash
# See which cluster each window is on
grep "Processing cluster_" results/sweep_logs/bin*.log | tail -10
```

### Check Completion Count
```bash
# Count completed clusters per bin
for i in {0..9}; do
    count=$(grep -c "Processing cluster_" results/sweep_logs/bin${i}.log 2>/dev/null || echo 0)
    echo "bin$i: $count / 86 clusters started"
done
```

### Check Success Rate
```bash
# Count successful primer designs
find results/parameter_sweep/cons_* -name "*.csv" 2>/dev/null | wc -l
```

### Real-time Log Monitoring
```bash
# Watch bin 0 progress
tail -f results/sweep_logs/bin0.log

# Watch all bins (split screen)
tail -f results/sweep_logs/bin*.log
```

---

## ⚠️ Factors That Affect Runtime

### Faster than Expected
- ✅ Small/medium clusters (most of the 859)
- ✅ ppdesign finds primers quickly at low conservation
- ✅ Efficient MAFFT alignments
- ✅ Good server performance

### Slower than Expected
- ⚠️ Large clusters (cluster_0000 = 535 seqs takes longer)
- ⚠️ High conservation values (0.7, 0.8) may take longer to compute
- ⚠️ Server load from other processes
- ⚠️ I/O bottlenecks with many parallel writes

---

## 🔄 What Happens After Completion

Once all 10 windows finish:

1. **Consolidate results** - Collect all successful primer pairs from `cons_*/cluster_*/`
2. **Analyze coverage** - See which conservation values worked best
3. **BLAST validation** - Validate primers against EC database (separate step)
4. **Tier 2** - Run parameter sweep on 16 taxonomy groups (~1-2 hours)
5. **Panel assembly** - Greedy selection for optimal primer set

---

## 📊 Quick Status Check Commands

```bash
# How many windows are still running?
tmux list-panes -t amoebozoa_v5_sweep -a | wc -l

# How many alignments created?
ls results/parameter_sweep/alignments/*.aln.fasta 2>/dev/null | wc -l

# How many conservation directories with results?
ls -d results/parameter_sweep/cons_* 2>/dev/null | wc -l

# Estimated % complete (rough)
completed=$(ls results/parameter_sweep/alignments/*.aln.fasta 2>/dev/null | wc -l)
echo "Scale: $completed / 859 = $(echo "scale=1; 100*$completed/859" | bc)% alignments done"
```

---

**Summary:** The parameter sweep is running now and should complete in **14-18 hours** (most likely **~14 hours**), finishing around **8-10 AM PDT on May 2, 2026**.

You can safely disconnect and check back tomorrow morning!
