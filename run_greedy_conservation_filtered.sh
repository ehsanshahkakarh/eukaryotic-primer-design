#!/bin/bash
#
# Run conservation-filtered greedy selection for all taxonomic panels
#
# Creates two filtered versions:
#   1. EXCLUDE low conservation (≥0.4): Removes primers from cons_0.2 and cons_0.3
#   2. HIGH conservation only (≥0.5): Only primers from highly conserved regions
#

set -e

BASE="/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data"
SCRIPT="$BASE/build_greedy_conservation_filtered.py"
ID_MAP="$BASE/blast_db/eukcensus_id_map.tsv"
UMBRELLA_DIR="$BASE/primer_project/18S_subset/umbrella_output"
MIN_SPEC=80.0

# Panel configurations: "panel_name|umbrella_number|display_name"
PANELS=(
    "alveolata|10|Alveolata"
    "amoebozoa_v5|01|Amoebozoa"
    "copepoda|14|Copepoda"
    "discoba|09|Discoba"
    "neocopepoda|13|Neocopepoda"
    "rhizaria|02|Rhizaria"
    "sordariomyceta|16|sordariomyceta"
    "stramenopiles|12|Stramenopiles"
)

echo "========================================================================"
echo "Conservation-Filtered Greedy Primer Selection"
echo "========================================================================"
echo ""
echo "Filter 1: EXCLUDE low conservation (cons_0.2, cons_0.3)"
echo "  - Removes primers with conservation < 0.4"
echo "  - Rationale: Low conservation may compromise specificity"
echo ""
echo "Filter 2: HIGH conservation only (cons >= 0.5)"
echo "  - Only includes primers from highly conserved regions"
echo "  - Rationale: Maximum reliability and specificity"
echo ""
echo "========================================================================"
echo ""

for entry in "${PANELS[@]}"; do
    IFS='|' read -r panel_name umbrella_num display_name <<< "$entry"
    panel_dir="$BASE/iterative_cluster_${panel_name}"
    umbrella="${UMBRELLA_DIR}/${umbrella_num}_${display_name}_umbrella.fna"

    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "Processing: ${display_name}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

    if [ ! -d "$panel_dir" ]; then
        echo "  ✗ Panel directory not found: $panel_dir"
        continue
    fi

    if [ ! -f "$umbrella" ]; then
        echo "  ✗ Umbrella file not found: $umbrella"
        continue
    fi
    
    # Filter 1: Exclude low conservation (min_cons=0.4)
    echo ""
    echo "  [1] Generating EXCLUDE-LOW panel (cons >= 0.4)..."
    output1="${panel_dir}/results/greedy_top30_ec_mincons04.csv"
    python3 "$SCRIPT" \
        --panel "$panel_dir" \
        --umbrella "$umbrella" \
        --id-map "$ID_MAP" \
        --output "$output1" \
        --top-n 30 \
        --min-spec "$MIN_SPEC" \
        --min-cons 0.4
    echo "  ✅ Created: $output1"
    
    # Filter 2: High conservation only (min_cons=0.5)
    echo ""
    echo "  [2] Generating HIGH-CONS panel (cons >= 0.5)..."
    output2="${panel_dir}/results/greedy_top30_ec_mincons05.csv"
    python3 "$SCRIPT" \
        --panel "$panel_dir" \
        --umbrella "$umbrella" \
        --id-map "$ID_MAP" \
        --output "$output2" \
        --top-n 30 \
        --min-spec "$MIN_SPEC" \
        --min-cons 0.5
    echo "  ✅ Created: $output2"
    
    # Also generate top-50 for diminishing returns analysis
    echo ""
    echo "  [3] Generating EXCLUDE-LOW panel (top-50 for analysis)..."
    output3="${panel_dir}/results/greedy_top50_ec_mincons04.csv"
    python3 "$SCRIPT" \
        --panel "$panel_dir" \
        --umbrella "$umbrella" \
        --id-map "$ID_MAP" \
        --output "$output3" \
        --top-n 50 \
        --min-spec "$MIN_SPEC" \
        --min-cons 0.4
    echo "  ✅ Created: $output3"
    
    echo ""
    echo "  Summary for ${display_name}:"
    if [ -f "$output1" ]; then
        cov=$(tail -1 "$output1" | awk -F',' '{printf "%.2f%%", $NF}')
        echo "    EXCLUDE-LOW (top-30): $cov coverage"
    fi
    if [ -f "$output2" ]; then
        cov=$(tail -1 "$output2" | awk -F',' '{printf "%.2f%%", $NF}')
        echo "    HIGH-CONS (top-30):   $cov coverage"
    fi
done

echo ""
echo "========================================================================"
echo "Completed: $(date)"
echo "========================================================================"
echo ""
