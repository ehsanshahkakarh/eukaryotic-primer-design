#!/usr/bin/env python3
"""
Generate publication-quality diminishing returns curves for greedy primer selection
Author: Ehsan Shahkakarh
Date: May 2026
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from pathlib import Path
import numpy as np

# Configuration
BASE_DIR = "/clusterfs/jgi/scratch/science/mgs/nelli/ehsan/UNI56v2/00data"
OUTPUT_DIR = os.path.join(BASE_DIR, "visuals")
Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)

# Panel configurations
PANELS = {
    "Amoebozoa": {"dir": "iterative_cluster_amoebozoa_v5", "color": "#E63946"},
    "Alveolata": {"dir": "iterative_cluster_alveolata", "color": "#F77F00"},
    "Copepoda": {"dir": "iterative_cluster_copepoda", "color": "#FCBF49"},
    "Discoba": {"dir": "iterative_cluster_discoba", "color": "#06A77D"},
    "Neocopepoda": {"dir": "iterative_cluster_neocopepoda", "color": "#118AB2"},
    "Rhizaria": {"dir": "iterative_cluster_rhizaria", "color": "#073B4C"},
    "Sordariomycetes": {"dir": "iterative_cluster_sordariomyceta", "color": "#8338EC"},
    "Stramenopiles": {"dir": "iterative_cluster_stramenopiles", "color": "#FF006E"}
}

def load_greedy_data(panel_dir):
    """Load greedy selection data for a panel."""
    file_v2 = os.path.join(BASE_DIR, panel_dir, "results", "greedy_top50_ec_v2.csv")
    file_orig = os.path.join(BASE_DIR, panel_dir, "results", "greedy_top30_ec.csv")
    
    if os.path.exists(file_v2):
        return pd.read_csv(file_v2)
    elif os.path.exists(file_orig):
        return pd.read_csv(file_orig)
    else:
        return None

# Load all data
all_data = {}
for panel_name, config in PANELS.items():
    print(f"Loading {panel_name}...")
    data = load_greedy_data(config['dir'])
    if data is not None:
        all_data[panel_name] = data
        print(f"  ✓ {len(data)} primers, {data['cumulative_ec_pct'].max():.1f}% coverage")
    else:
        print(f"  ✗ No data found")

print(f"\nLoaded data for {len(all_data)} panels")

# Set matplotlib style
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
plt.rcParams['font.size'] = 10
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9
plt.rcParams['legend.fontsize'] = 9
plt.rcParams['figure.titlesize'] = 14

# ============================================================================
# PLOT 1: Grid of individual panels
# ============================================================================

print("\nGenerating grid plot...")

fig, axes = plt.subplots(4, 2, figsize=(14, 12))
fig.suptitle('Greedy Set-Cover Primer Selection: Diminishing Returns Analysis', 
             fontsize=16, fontweight='bold', y=0.995)

axes = axes.flatten()

for idx, (panel_name, data) in enumerate(all_data.items()):
    ax = axes[idx]
    color = PANELS[panel_name]['color']
    
    ax.plot(data['rank'], data['cumulative_ec_pct'], 
            'o-', color=color, linewidth=2.5, markersize=4, alpha=0.8)
    ax.fill_between(data['rank'], 0, data['cumulative_ec_pct'], 
                     color=color, alpha=0.15)
    
    ax.axvline(30, color='red', linestyle='--', linewidth=1.5, alpha=0.7, label='Top-30')
    ax.axhline(95, color='gray', linestyle=':', linewidth=1, alpha=0.5)
    
    ax.set_title(panel_name, fontweight='bold', fontsize=12)
    ax.set_xlabel('Number of Primers')
    ax.set_ylabel('Coverage (%)')
    ax.set_xlim(0, max(data['rank']) + 2)
    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.3)

# Remove empty subplots if any
for idx in range(len(all_data), len(axes)):
    fig.delaxes(axes[idx])

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'greedy_coverage_curves_grid.png'),
            dpi=300, bbox_inches='tight', facecolor='white')
plt.close()

print("  ✓ Saved: greedy_coverage_curves_grid.png")

# ============================================================================
# PLOT 2: Overlaid comparison
# ============================================================================

print("\nGenerating overlay plot...")

fig, ax = plt.subplots(figsize=(12, 7))

for panel_name, data in all_data.items():
    color = PANELS[panel_name]['color']
    ax.plot(data['rank'], data['cumulative_ec_pct'],
            'o-', color=color, linewidth=2.5, markersize=5,
            alpha=0.8, label=panel_name)

ax.axvline(30, color='gray', linestyle='--', linewidth=2, alpha=0.7)
ax.text(30, 5, 'Top-30\nCutoff', ha='center', va='bottom',
        fontsize=10, fontweight='bold', color='gray')

ax.set_xlabel('Number of Primer Pairs', fontsize=12, fontweight='bold')
ax.set_ylabel('Cumulative Coverage (%)', fontsize=12, fontweight='bold')
ax.set_title('Comparative Greedy Primer Selection Across Taxonomic Groups',
             fontsize=14, fontweight='bold', pad=15)
ax.set_xlim(0, 52)
ax.set_ylim(0, 105)
ax.legend(loc='lower right', framealpha=0.9, edgecolor='gray')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'greedy_coverage_overlay.png'),
            dpi=300, bbox_inches='tight', facecolor='white')
plt.close()

print("  ✓ Saved: greedy_coverage_overlay.png")

# ============================================================================
# PLOT 3: Marginal gains grid
# ============================================================================

print("\nGenerating marginal gains plot...")

fig, axes = plt.subplots(4, 2, figsize=(14, 12))
fig.suptitle('Marginal Coverage Gain per Primer: Diminishing Returns',
             fontsize=16, fontweight='bold', y=0.995)

axes = axes.flatten()

for idx, (panel_name, data) in enumerate(all_data.items()):
    ax = axes[idx]
    color = PANELS[panel_name]['color']

    # Calculate marginal gains
    marginal = [data['cumulative_ec_pct'].iloc[0]]
    marginal.extend(data['cumulative_ec_pct'].diff()[1:])

    ax.bar(data['rank'], marginal, color=color, alpha=0.7, edgecolor='none')
    ax.axvline(30, color='red', linestyle='--', linewidth=1.5, alpha=0.7)

    ax.set_title(panel_name, fontweight='bold', fontsize=12)
    ax.set_xlabel('Primer Rank')
    ax.set_ylabel('Marginal Gain (%)')
    ax.set_xlim(0, max(data['rank']) + 2)
    ax.grid(True, alpha=0.3, axis='y')

for idx in range(len(all_data), len(axes)):
    fig.delaxes(axes[idx])

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'greedy_marginal_gain_grid.png'),
            dpi=300, bbox_inches='tight', facecolor='white')
plt.close()

print("  ✓ Saved: greedy_marginal_gain_grid.png")

# ============================================================================
# PLOT 4-11: Individual high-quality plots for each panel
# ============================================================================

print("\nGenerating individual panel plots...")

for panel_name, data in all_data.items():
    color = PANELS[panel_name]['color']

    # Get milestones
    cov_10 = data.loc[data['rank'] == 10, 'cumulative_ec_pct'].values
    cov_20 = data.loc[data['rank'] == 20, 'cumulative_ec_pct'].values
    cov_30 = data.loc[data['rank'] == 30, 'cumulative_ec_pct'].values
    cov_max = data['cumulative_ec_pct'].max()

    cov_10 = cov_10[0] if len(cov_10) > 0 else 0
    cov_20 = cov_20[0] if len(cov_20) > 0 else 0
    cov_30 = cov_30[0] if len(cov_30) > 0 else 0

    # Main coverage curve
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.fill_between(data['rank'], 0, data['cumulative_ec_pct'],
                     color=color, alpha=0.2)
    ax.plot(data['rank'], data['cumulative_ec_pct'],
            'o-', color=color, linewidth=3, markersize=6, alpha=0.9)

    ax.axvline(30, color='red', linestyle='--', linewidth=2, alpha=0.7)
    ax.axhline(95, color='gray', linestyle=':', linewidth=1.5, alpha=0.5)

    # Add milestone annotations
    ax.text(0.05, 0.95,
            f"Top-10: {cov_10:.1f}%\nTop-20: {cov_20:.1f}%\nTop-30: {cov_30:.1f}%\nMax: {cov_max:.1f}%",
            transform=ax.transAxes, fontsize=11, fontweight='bold',
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    ax.text(30, 10, 'Top-30\nCutoff', ha='center', va='bottom',
            fontsize=10, fontweight='bold', color='red')

    ax.set_xlabel('Number of Primer Pairs', fontsize=12, fontweight='bold')
    ax.set_ylabel('Cumulative Coverage (%)', fontsize=12, fontweight='bold')
    ax.set_title(f'{panel_name}: Greedy Selection Coverage Curve',
                 fontsize=14, fontweight='bold', pad=15)
    ax.set_xlim(0, max(data['rank']) + 2)
    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.3)

    filename = panel_name.lower().replace(' ', '_')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f'greedy_curve_{filename}.png'),
                dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()

    print(f"  ✓ Saved: greedy_curve_{filename}.png")

# ============================================================================
# Summary table
# ============================================================================

print("\nGenerating summary table...")

summary_data = []
for panel_name, data in all_data.items():
    cov_10 = data.loc[data['rank'] == 10, 'cumulative_ec_pct'].values
    cov_20 = data.loc[data['rank'] == 20, 'cumulative_ec_pct'].values
    cov_30 = data.loc[data['rank'] == 30, 'cumulative_ec_pct'].values

    cov_10 = float(cov_10[0]) if len(cov_10) > 0 else 0
    cov_20 = float(cov_20[0]) if len(cov_20) > 0 else 0
    cov_30 = float(cov_30[0]) if len(cov_30) > 0 else 0
    cov_max = float(data['cumulative_ec_pct'].max())

    gain_10to20 = cov_20 - cov_10
    gain_20to30 = cov_30 - cov_20
    gain_30tomax = cov_max - cov_30

    summary_data.append({
        'Panel': panel_name,
        'Total_Primers': len(data),
        'Cov_Top10': f"{cov_10:.1f}%",
        'Cov_Top20': f"{cov_20:.1f}%",
        'Cov_Top30': f"{cov_30:.1f}%",
        'Cov_Max': f"{cov_max:.1f}%",
        'Gain_10to20': f"{gain_10to20:.1f}%",
        'Gain_20to30': f"{gain_20to30:.1f}%",
        'Gain_30toMax': f"{gain_30tomax:.1f}%",
        'Diminishing_Ratio': f"{gain_30tomax/gain_20to30:.2f}" if gain_20to30 > 0 else "N/A"
    })

summary_df = pd.DataFrame(summary_data)
summary_df.to_csv(os.path.join(OUTPUT_DIR, 'greedy_summary_table.csv'), index=False)

print("\n" + "="*70)
print("Summary Table:")
print("="*70)
print(summary_df.to_string(index=False))

print("\n" + "="*70)
print("All plots generated successfully!")
print(f"Output directory: {OUTPUT_DIR}")
print("="*70)
print("\nGenerated files:")
print("  • greedy_coverage_curves_grid.png")
print("  • greedy_coverage_overlay.png")
print("  • greedy_marginal_gain_grid.png")
print("  • greedy_curve_[panel].png (×8)")
print("  • greedy_summary_table.csv")
print()
