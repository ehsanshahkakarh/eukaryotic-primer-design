#!/usr/bin/env bash
# Tm Window Smoke Test - Compare different Tm ranges on largest cluster
set -eo pipefail

V5_BASE="/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data/iterative_cluster_amoebozoa_v5"
cd "$V5_BASE"

# Test cluster (largest one for robust test)
TEST_CLUSTER="results/cluster_80pct/clusters/cluster_0000.fasta"
TEST_OUTPUT="results/tm_smoke_test"
mkdir -p "$TEST_OUTPUT"

# Set up environment
CONDA_BASE="/clusterfs/jgi/groups/science/homes/ehsankakar/miniconda3"
MAFFT_BIN="$CONDA_BASE/envs/ek_env/bin"
PPDESIGN_BIN="$CONDA_BASE/bin"

export PATH="$PPDESIGN_BIN:$MAFFT_BIN:$PATH"

# Verify tools
which ppdesign || { echo "ERROR: ppdesign not found in $PPDESIGN_BIN"; exit 1; }
which mafft || { echo "ERROR: mafft not found in $MAFFT_BIN"; exit 1; }

echo "================================================================="
echo "Tm Window Smoke Test"
echo "================================================================="
echo "Test cluster: cluster_0000 (535 sequences)"
echo "Conservation: 0.5"
echo "Amplicon: 1000-2000 bp"
echo ""

# Run MSA (only once, reuse for all tests)
echo "Running MAFFT alignment..."
if [ ! -f "$TEST_OUTPUT/cluster_0000.aln.fasta" ]; then
    mafft --auto "$TEST_CLUSTER" > "$TEST_OUTPUT/cluster_0000.aln.fasta" 2>&1 | tail -5
fi

echo ""
echo "Testing different Tm windows:"
echo ""

# Test 1: Tm 66-70 (current)
echo "=== Test 1: Tm 66-70°C (current) ==="
ppdesign primer main \
    --fasta-input "$TEST_OUTPUT/cluster_0000.aln.fasta" \
    --output-dir "$TEST_OUTPUT/tm_66_70" \
    --conservation 0.5 \
    --amplicon-min 1000 \
    --amplicon-max 2000 \
    --tm-range 66 70 \
    --max-degenerate-positions 3 \
    --method msa \
    2>&1 | grep -E "(primers found|No primers)" || echo "Run complete"

primer_count_1=$(find "$TEST_OUTPUT/tm_66_70" -name "*.csv" -exec wc -l {} \; 2>/dev/null | head -1 | awk '{print $1-1}' || echo "0")
echo "Primers found: $primer_count_1"
echo ""

# Test 2: Tm 67-69 (tighter)
echo "=== Test 2: Tm 67-69°C (tighter) ==="
ppdesign primer main \
    --fasta-input "$TEST_OUTPUT/cluster_0000.aln.fasta" \
    --output-dir "$TEST_OUTPUT/tm_67_69" \
    --conservation 0.5 \
    --amplicon-min 1000 \
    --amplicon-max 2000 \
    --tm-range 67 69 \
    --max-degenerate-positions 3 \
    --method msa \
    2>&1 | grep -E "(primers found|No primers)" || echo "Run complete"

primer_count_2=$(find "$TEST_OUTPUT/tm_67_69" -name "*.csv" -exec wc -l {} \; 2>/dev/null | head -1 | awk '{print $1-1}' || echo "0")
echo "Primers found: $primer_count_2"
echo ""

# Test 3: Tm 67-70 (asymmetric)
echo "=== Test 3: Tm 67-70°C (asymmetric) ==="
ppdesign primer main \
    --fasta-input "$TEST_OUTPUT/cluster_0000.aln.fasta" \
    --output-dir "$TEST_OUTPUT/tm_67_70" \
    --conservation 0.5 \
    --amplicon-min 1000 \
    --amplicon-max 2000 \
    --tm-range 67 70 \
    --max-degenerate-positions 3 \
    --method msa \
    2>&1 | grep -E "(primers found|No primers)" || echo "Run complete"

primer_count_3=$(find "$TEST_OUTPUT/tm_67_70" -name "*.csv" -exec wc -l {} \; 2>/dev/null | head -1 | awk '{print $1-1}' || echo "0")
echo "Primers found: $primer_count_3"
echo ""

# Summary
echo "================================================================="
echo "SMOKE TEST SUMMARY"
echo "================================================================="
echo ""
echo "Tm Window        Primers Found    Change from 66-70"
echo "-----------------------------------------------------------"
printf "66-70°C (4°C)    %-15s  baseline\n" "$primer_count_1"
printf "67-69°C (2°C)    %-15s  %+d\n" "$primer_count_2" "$((primer_count_2 - primer_count_1))"
printf "67-70°C (3°C)    %-15s  %+d\n" "$primer_count_3" "$((primer_count_3 - primer_count_1))"
echo ""

# Recommendation
if [ "$primer_count_2" -gt 0 ] && [ "$primer_count_2" -ge "$((primer_count_1 / 2))" ]; then
    echo "✅ RECOMMENDATION: Can use Tm 67-69°C (tighter window)"
    echo "   Retains sufficient primers while improving specificity"
elif [ "$primer_count_3" -gt "$primer_count_1" ]; then
    echo "✅ RECOMMENDATION: Use Tm 67-70°C (asymmetric)"
    echo "   Provides more primers than current 66-70"
else
    echo "⚠️  RECOMMENDATION: Keep Tm 66-70°C (current)"
    echo "   Tighter windows reduce primers too much"
fi

echo ""
echo "================================================================="
