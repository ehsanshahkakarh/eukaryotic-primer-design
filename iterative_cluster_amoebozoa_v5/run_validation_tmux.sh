#!/usr/bin/env bash
# Master script to launch BLAST validation across 10 tmux windows
# Validates ALL primers from parameter sweep (regular + subclusters)
# Runs BOTH EC validation and comprehensive validation
set -eo pipefail

V5_BASE="/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data/iterative_cluster_amoebozoa_v5"
cd "$V5_BASE"

SESSION_NAME="amoebozoa_v5_validation"
WINDOWS=10

echo "================================================================="
echo "Amoebozoa v5 - BLAST Validation Setup"
echo "================================================================="
echo "Session: $SESSION_NAME"
echo "Windows: $WINDOWS (parallel validation bins)"
echo ""
echo "Validation tasks:"
echo "  1. EC BLAST validation (against EukCensus-only DB)"
echo "  2. Comprehensive BLAST validation (against full 18S DB)"
echo ""
echo "Total work units:"
echo "  - Regular clusters: 850 × 7 conservation = 5,950 combos"
echo "  - Subclusters: 124 × 7 conservation = 868 combos"
echo "  - TOTAL: 6,818 × 2 validations = 13,636 validation runs"
echo "================================================================="
echo ""

# Kill existing session if it exists
if tmux has-session -t "$SESSION_NAME" 2>/dev/null; then
    echo "⚠️  Session '$SESSION_NAME' already exists!"
    read -p "Kill and recreate? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        tmux kill-session -t "$SESSION_NAME"
        echo "✓ Killed existing session"
    else
        echo "Aborted"
        exit 1
    fi
fi

echo "Creating tmux session with $WINDOWS windows..."
echo ""

# Create session and first window
tmux new-session -d -s "$SESSION_NAME" -n "bin0"

# Create additional windows
for i in $(seq 1 $((WINDOWS - 1))); do
    tmux new-window -t "$SESSION_NAME:$i" -n "bin$i"
done

echo "✓ Created $WINDOWS tmux windows"
echo ""

# Launch validation in each window
# Each bin gets 1/10 of the clusters
# We'll process clusters in order: 0-85, 86-171, etc.

for bin in $(seq 0 $((WINDOWS - 1))); do
    start=$((bin * 86))
    end=$((start + 85))
    
    # Last bin gets remaining clusters
    if [ $bin -eq $((WINDOWS - 1)) ]; then
        end=858
    fi
    
    echo "Window $bin: processing clusters $start-$end"
    
    # Send commands to this window
    tmux send-keys -t "$SESSION_NAME:$bin" "cd $V5_BASE" C-m
    tmux send-keys -t "$SESSION_NAME:$bin" "echo '=== Bin $bin: Validating clusters $start-$end ==='" C-m
    tmux send-keys -t "$SESSION_NAME:$bin" "./src/run_bin_validation.sh $bin $start $end" C-m
done

echo ""
echo "================================================================="
echo "✅ Tmux session '$SESSION_NAME' created and launched!"
echo "================================================================="
echo ""
echo "To attach: tmux attach -t $SESSION_NAME"
echo "To switch windows: Ctrl+b then 0-9"
echo "To detach: Ctrl+b then d"
echo ""
echo "Monitor progress:"
echo "  tail -f results/validation_logs/bin*.log"
echo ""
echo "Estimated time: 8-12 hours (parallelized)"
echo "================================================================="
