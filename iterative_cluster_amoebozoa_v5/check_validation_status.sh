#!/bin/bash
# Quick status checker for validation progress

V5="/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data/iterative_cluster_amoebozoa_v5"

echo "═══════════════════════════════════════════════════════════"
echo "   AMOEBOZOA V5 VALIDATION STATUS"
echo "═══════════════════════════════════════════════════════════"
echo ""

# Check if tmux session is running
if tmux has-session -t amoebozoa_v5_validation 2>/dev/null; then
    echo "✅ Tmux session 'amoebozoa_v5_validation' is RUNNING"
else
    echo "❌ Tmux session 'amoebozoa_v5_validation' is NOT running"
fi

echo ""
echo "📊 PROGRESS BY BIN:"
echo "─────────────────────────────────────────────────────────"
for i in {0..9}; do
    log="$V5/results/validation_logs/bin$i.log"
    if [ -f "$log" ]; then
        # Get last progress line
        progress=$(grep -oP '\[\K[0-9]+(?=\])' "$log" | tail -1)
        # Check if complete
        if grep -q "Bin $i Complete" "$log"; then
            summary=$(grep "Total:" "$log" | tail -1)
            echo "  bin$i: ✅ COMPLETE - $summary"
        elif [ -n "$progress" ]; then
            echo "  bin$i: ⏳ IN PROGRESS - processed ~$progress jobs"
        else
            echo "  bin$i: 🔄 STARTING..."
        fi
    else
        echo "  bin$i: ⚠️  No log file yet"
    fi
done

echo ""
echo "📁 VALIDATION RESULTS:"
echo "─────────────────────────────────────────────────────────"
ec_count=$(find "$V5/results/parameter_sweep" -type f -name "validation_summary.csv" -path "*/EC_blast_validation/*" 2>/dev/null | wc -l)
comp_count=$(find "$V5/results/parameter_sweep" -type f -name "validation_summary.csv" -path "*/blast_validation/*" -not -path "*/EC_blast_validation/*" 2>/dev/null | wc -l)

echo "  EC validations complete: $ec_count"
echo "  Comprehensive validations complete: $comp_count"
echo "  Target: ~5,100 each (850 clusters × 6 avg conservation values)"

echo ""
echo "🔍 RECENT ACTIVITY:"
echo "─────────────────────────────────────────────────────────"
ls -lt "$V5/results/validation_logs/"*.log 2>/dev/null | head -3 | awk '{print "  " $9 " - " $6 " " $7 " " $8}'

echo ""
echo "═══════════════════════════════════════════════════════════"
echo ""
echo "Commands:"
echo "  Attach to session:  tmux attach -t amoebozoa_v5_validation"
echo "  Watch logs:         tail -f $V5/results/validation_logs/bin*.log"
echo "  Kill session:       tmux kill-session -t amoebozoa_v5_validation"
echo ""
