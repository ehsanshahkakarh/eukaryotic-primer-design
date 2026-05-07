#!/usr/bin/env bash
# Run EC-based greedy selection on all iterative cluster panels
# Generates top-30 EC-based primer panels with multiple size options (10, 20, 30, 40, 50)

set -euo pipefail

BASE="/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data"
SCRIPT="$BASE/build_single_panel_greedy_ec.py"
ID_MAP="$BASE/blast_db/eukcensus_id_map.tsv"
UMBRELLA_DIR="$BASE/primer_project/18S_subset/umbrella_output"

echo "========================================================================"
echo "EC-Based Greedy Panel Selection - All Panels"
echo "========================================================================"
echo "Started: $(date)"
echo ""

# Panel configurations: "panel_dir|umbrella_number|umbrella_name|target_seqs"
PANELS=(
    "iterative_cluster_alveolata|10|Alveolata|3483"
    "iterative_cluster_amoebozoa_v5|01|Amoebozoa|8827"
    "iterative_cluster_copepoda|14|Copepoda|1459"
    "iterative_cluster_discoba|09|Discoba|2432"
    "iterative_cluster_neocopepoda|13|Neocopepoda|1464"
    "iterative_cluster_rhizaria|02|Rhizaria|7346"
    "iterative_cluster_sordariomyceta|16|sordariomyceta|11187"
    "iterative_cluster_stramenopiles|12|Stramenopiles|5235"
)

# Run greedy selection for each panel
for config in "${PANELS[@]}"; do
    IFS='|' read -r panel_dir num name target <<< "$config"
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "Processing: $name"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    umbrella_file="${UMBRELLA_DIR}/${num}_${name}_umbrella.fna"
    
    if [ ! -f "$umbrella_file" ]; then
        echo "⚠️  WARNING: Umbrella file not found: $umbrella_file"
        echo "   Skipping $name..."
        continue
    fi
    
    # Generate multiple panel sizes
    for n in 10 20 30 40 50; do
        output="${panel_dir}/results/greedy_top${n}_ec_v2.csv"
        
        echo ""
        echo "  Generating top-${n} panel..."
        
        python3 "$SCRIPT" \
            --panel "$panel_dir" \
            --umbrella "$umbrella_file" \
            --id-map "$ID_MAP" \
            --output "$output" \
            --top-n "$n" \
            --min-spec 80.0 2>&1 | grep -E "(Loaded|Found|selected|coverage|Output)" || true
        
        if [ -f "$output" ]; then
            echo "  ✅ Created: $output"
        else
            echo "  ❌ Failed to create: $output"
        fi
    done
    
    echo ""
    echo "  Summary for $name:"
    if [ -f "${panel_dir}/results/greedy_top30_ec_v2.csv" ]; then
        # Extract final coverage from top-30
        final_cov=$(tail -1 "${panel_dir}/results/greedy_top30_ec_v2.csv" | awk -F',' '{print $NF}')
        echo "    Top-30 coverage: ${final_cov}%"
    fi
done

echo ""
echo "========================================================================"
echo "Generating Comparison Table"
echo "========================================================================"
echo ""

# Create comparison table
echo "Panel,Target_Seqs,Top10_Cov,Top20_Cov,Top30_Cov,Top40_Cov,Top50_Cov" > greedy_comparison_table.csv

for config in "${PANELS[@]}"; do
    IFS='|' read -r panel_dir num name target <<< "$config"
    
    row="$name,$target"
    
    for n in 10 20 30 40 50; do
        output="${panel_dir}/results/greedy_top${n}_ec_v2.csv"
        if [ -f "$output" ]; then
            cov=$(tail -1 "$output" | awk -F',' '{print $NF}')
            row="${row},${cov}"
        else
            row="${row},N/A"
        fi
    done
    
    echo "$row" >> greedy_comparison_table.csv
done

echo "Comparison table created: greedy_comparison_table.csv"
echo ""

# Display the table
echo "Coverage Comparison Across Panel Sizes:"
echo "========================================"
column -t -s',' greedy_comparison_table.csv 2>/dev/null || cat greedy_comparison_table.csv

echo ""
echo "========================================================================"
echo "Completed: $(date)"
echo "========================================================================"
