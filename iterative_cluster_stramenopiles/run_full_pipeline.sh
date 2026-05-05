#!/usr/bin/env bash
# Stramenopiles Primer Panel — LONG-READ (1000-1800bp amplicons)
# Tiers 1-4 sequentially. Run in tmux.
set -uo pipefail

BASE="/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data"
TAXON_BASE="$BASE/iterative_cluster_stramenopiles"
TARGET_TAXON="Stramenopiles"
INPUT_FNA="$BASE/primer_project/18S_subset/umbrella_output/12_Stramenopiles_umbrella.fna"
cd "$TAXON_BASE"

LOG="$TAXON_BASE/pipeline.log"
exec > >(tee -a "$LOG") 2>&1

V3_SRC="$BASE/iterative_cluster_amoebozoa_v3/src"
PIXI_BIN="$TAXON_BASE/ppdesign/.pixi/envs/default/bin"
MAFFT_BIN="/clusterfs/jgi/groups/science/homes/ehsankakar/miniconda3/envs/ek_env/bin"
VSEARCH="$MAFFT_BIN/vsearch"
export PATH="$PIXI_BIN:$MAFFT_BIN:$PATH"

echo "################################################################"
echo "# $TARGET_TAXON PRIMER PANEL — LONG-READ (1000-1800bp)"
echo "# Started: $(date)"
echo "################################################################"

# ── SETUP: Filter sequences ≥1200bp ──────────────────────────────
echo ""
echo ">>> SETUP: Filtering sequences ≥1200bp"
DATA_FASTA="$TAXON_BASE/data/all_${TARGET_TAXON,,}_1200bp.fasta"
if [ ! -f "$DATA_FASTA" ]; then
  python3 - <<PYEOF
from Bio import SeqIO
import sys
count = 0
with open("$DATA_FASTA", "w") as out:
    for rec in SeqIO.parse("$INPUT_FNA", "fasta"):
        if len(rec.seq) >= 1200:
            out.write(f">{rec.id}\n{rec.seq}\n")
            count += 1
print(f"  Kept {count} sequences >= 1200bp")
PYEOF
else
  echo "  Already done"
fi

# ── SETUP: Cluster at 80% identity ───────────────────────────────
echo ""
echo ">>> SETUP: vsearch clustering at 80%"
mkdir -p results/full_80pct
if [ ! -f results/full_80pct/clusters_80pct.uc ]; then
  "$VSEARCH" --cluster_fast "$DATA_FASTA" \
    --id 0.80 \
    --uc results/full_80pct/clusters_80pct.uc \
    --centroids results/full_80pct/centroids_80pct.fasta \
    --threads 8 --minseqlength 200 2>&1
else
  echo "  Already done"
fi

# ── SETUP: Split clusters ─────────────────────────────────────────
echo ""
echo ">>> SETUP: Splitting clusters into per-cluster FASTAs"
if [ ! -d results/full_80pct/clusters ] || [ -z "$(ls results/full_80pct/clusters 2>/dev/null)" ]; then
  python3 "$V3_SRC/split_clusters.py" \
    --uc results/full_80pct/clusters_80pct.uc \
    --fasta "$DATA_FASTA" \
    --outdir results/full_80pct/clusters \
    --singletons results/full_80pct/singletons.fasta
else
  echo "  Already done"
fi

# ── TIER 1 ────────────────────────────────────────────────────────
echo ""
echo ">>> TIER 1: Primer design + BLAST validation (1000-1800bp)"
bash src/run_tier1.sh

# ── TIER 2 ────────────────────────────────────────────────────────
echo ""
echo ">>> TIER 2: Singleton grouping + primer design"
python3 "$V3_SRC/group_singletons_by_taxonomy.py" \
  --singletons results/full_80pct/singletons.fasta \
  --eukcensus data/eukcensus_18S.clusters.97.tsv \
  --outdir results/taxonomy_singletons/groups
bash src/run_tier2.sh

# ── TIER 3 ────────────────────────────────────────────────────────
echo ""
echo ">>> TIER 3: Rescue sweep for failed clusters"
python3 "$V3_SRC/rescue_sweep.py" \
  --tier1-best results/full_80pct/best_primers_tier1.csv \
  --tier2-best results/taxonomy_singletons/best_primers_tier2.csv \
  --tier1-clusters results/full_80pct/clusters \
  --tier2-groups results/taxonomy_singletons/groups \
  --tier1-primers results/full_80pct/primers_msa \
  --tier2-primers results/taxonomy_singletons/primers_msa \
  --outdir results/rescue_sweeps \
  --blast-db blast_db/18S_comprehensive \
  --target-taxon "$TARGET_TAXON" \
  --ppdesign "$TAXON_BASE/ppdesign/.venv/bin/ppdesign" \
  --pixi-bin "$PIXI_BIN" \
  --threshold 80.0

# ── TIER 4 ────────────────────────────────────────────────────────
echo ""
echo ">>> TIER 4: Greedy panel assembly"
python3 "$V3_SRC/assemble_panel.py" \
  --base "$TAXON_BASE" \
  --outdir results \
  --max-primers 100 \
  --total-seqs 5235

# ── TOP-50 subset ─────────────────────────────────────────────────
if [ -f results/full_panel_greedy.csv ]; then
  head -1 results/full_panel_greedy.csv > results/greedy_top50_primers.csv
  tail -n +2 results/full_panel_greedy.csv | head -50 >> results/greedy_top50_primers.csv
  echo "  Top-50 saved to results/greedy_top50_primers.csv"
fi

echo ""
echo "################################################################"
echo "# PIPELINE COMPLETE: $(date)"
echo "# $TARGET_TAXON — Results in: $TAXON_BASE/results/"
echo "################################################################"
