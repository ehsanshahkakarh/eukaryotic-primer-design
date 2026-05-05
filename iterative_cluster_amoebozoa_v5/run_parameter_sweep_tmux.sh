#!/usr/bin/env bash
# Master script to launch parameter sweep across 10 tmux windows
# Each window processes ~86 clusters with 7 conservation values (0.2-0.8)
set -eo pipefail

V5_BASE="/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data/iterative_cluster_amoebozoa_v5"
cd "$V5_BASE"

SESSION_NAME="amoebozoa_v5_sweep"
TOTAL_CLUSTERS=859
WINDOWS=10
CLUSTERS_PER_WINDOW=86

# Conservation values - FULL RANGE (0.2 to 0.8 in 0.1 increments)
CONSERVATIONS="0.2 0.3 0.4 0.5 0.6 0.7 0.8"

# Fixed parameters - MATCHING Rhizaria sweep_tm68
TM_MIN=62
TM_MAX=68
AMP_MIN=1000
AMP_MAX=2000
MAX_DEG=3

echo "================================================================="
echo "Amoebozoa v5 - Parameter Sweep Setup"
echo "================================================================="
echo "Session: $SESSION_NAME"
echo "Windows: $WINDOWS"
echo "Clusters: $TOTAL_CLUSTERS"
echo "Clusters per window: ~$CLUSTERS_PER_WINDOW"
echo ""
echo "Parameters (MATCHING Rhizaria sweep_tm68):"
echo "  Conservation: $CONSERVATIONS"
echo "  Tm range: $TM_MIN-$TM_MAX °C (max diff: 2 °C)"
echo "  Amplicon: $AMP_MIN-$AMP_MAX bp"
echo "  Max degeneracy: $MAX_DEG"
echo ""
echo "Total runs: $TOTAL_CLUSTERS clusters × 7 conservation values = 6,013 runs"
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

# Function to calculate cluster range for each bin
get_cluster_range() {
    local bin=$1
    local start=$((bin * CLUSTERS_PER_WINDOW))
    local end=$((start + CLUSTERS_PER_WINDOW - 1))
    
    # Last bin gets remaining clusters
    if [ $bin -eq $((WINDOWS - 1)) ]; then
        end=$((TOTAL_CLUSTERS - 1))
    fi
    
    echo "$start $end"
}

# Launch parameter sweep in each window
for bin in $(seq 0 $((WINDOWS - 1))); do
    read start_idx end_idx <<< $(get_cluster_range $bin)
    
    echo "Window $bin: cluster_$(printf "%04d" $start_idx) to cluster_$(printf "%04d" $end_idx)"
    
    # Send commands to this window
    tmux send-keys -t "$SESSION_NAME:$bin" "cd $V5_BASE" C-m
    tmux send-keys -t "$SESSION_NAME:$bin" "echo '=== Bin $bin: Clusters $start_idx-$end_idx ==='" C-m
    tmux send-keys -t "$SESSION_NAME:$bin" "./src/run_bin_parameter_sweep.sh $bin $start_idx $end_idx" C-m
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
echo "  tail -f results/sweep_logs/bin*.log"
echo ""
echo "================================================================="
