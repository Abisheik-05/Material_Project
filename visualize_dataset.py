#!/usr/bin/env python3
"""
Visualization scripts for materials dataset analysis.

Creates:
- Distribution plots for each property
- Correlation heatmap
- Histograms with statistics
- Element composition analysis
"""

import logging
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from pathlib import Path
from typing import List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
COLORS = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']


class MaterialsVisualizer:
    """Create publication-quality visualizations."""
    
    def __init__(self, df: pd.DataFrame, output_dir: str = "visualizations"):
        """Initialize visualizer."""
        self.df = df
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        logger.info(f"Visualizations will be saved to {self.output_dir}")
    
    def plot_property_distributions(self) -> None:
        """Create distribution plots for each property."""
        logger.info("Creating property distribution plots...")
        
        properties = [
            "band_gap",
            "formation_energy_per_atom",
            "density",
            "energy_above_hull",
            "volume",
            "nsites"
        ]
        
        fig = plt.figure(figsize=(16, 12))
        gs = gridspec.GridSpec(3, 2, figure=fig)
        
        for idx, prop in enumerate(properties):
            if prop not in self.df.columns:
                continue
            
            ax = fig.add_subplot(gs[idx // 2, idx % 2])
            data = self.df[prop].dropna()
            
            # Histogram with KDE
            ax.hist(data, bins=50, alpha=0.7, color=COLORS[idx % len(COLORS)], edgecolor='black')
            ax.set_xlabel(prop, fontsize=12, fontweight='bold')
            ax.set_ylabel('Count', fontsize=12, fontweight='bold')
            ax.set_title(f'{prop} Distribution (n={len(data)})', fontsize=13, fontweight='bold')
            
            # Add statistics
            stats_text = f"μ={data.mean():.3f}\nσ={data.std():.3f}\nmed={data.median():.3f}"
            ax.text(0.98, 0.97, stats_text, transform=ax.transAxes,
                   verticalalignment='top', horizontalalignment='right',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                   fontsize=10, family='monospace')
            
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        output_file = self.output_dir / "01_property_distributions.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        logger.info(f"✓ Saved: {output_file}")
        plt.close()
    
    def plot_correlation_heatmap(self) -> None:
        """Create correlation heatmap."""
        logger.info("Creating correlation heatmap...")
        
        # Select numeric columns
        numeric_cols = [
            "band_gap",
            "formation_energy_per_atom",
            "density",
            "energy_above_hull",
            "volume",
            "nsites"
        ]
        numeric_cols = [col for col in numeric_cols if col in self.df.columns]
        
        # Calculate correlation
        corr = self.df[numeric_cols].corr()
        
        # Create heatmap
        fig, ax = plt.subplots(figsize=(10, 8))
        
        im = ax.imshow(corr, cmap='coolwarm', aspect='auto', vmin=-1, vmax=1)
        
        # Set ticks and labels
        ax.set_xticks(np.arange(len(numeric_cols)))
        ax.set_yticks(np.arange(len(numeric_cols)))
        ax.set_xticklabels(numeric_cols, rotation=45, ha='right')
        ax.set_yticklabels(numeric_cols)
        
        # Add correlation values
        for i in range(len(numeric_cols)):
            for j in range(len(numeric_cols)):
                text = ax.text(j, i, f'{corr.iloc[i, j]:.2f}',
                             ha="center", va="center", color="black", fontsize=10)
        
        plt.colorbar(im, ax=ax, label='Correlation')
        ax.set_title('Property Correlation Matrix', fontsize=14, fontweight='bold', pad=20)
        
        plt.tight_layout()
        output_file = self.output_dir / "02_correlation_heatmap.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        logger.info(f"✓ Saved: {output_file}")
        plt.close()
    
    def plot_element_composition(self) -> None:
        """Plot element composition analysis."""
        logger.info("Creating element composition plot...")
        
        # Count elements
        element_counts = {}
        for elements_str in self.df["elements"].dropna():
            for element in elements_str.split(","):
                element = element.strip()
                element_counts[element] = element_counts.get(element, 0) + 1
        
        # Get top 20
        top_elements = sorted(element_counts.items(), key=lambda x: x[1], reverse=True)[:20]
        elements, counts = zip(*top_elements)
        
        # Create bar chart
        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.bar(range(len(elements)), counts, color=COLORS[0], edgecolor='black', alpha=0.7)
        
        # Customize
        ax.set_xticks(range(len(elements)))
        ax.set_xticklabels(elements, rotation=45, ha='right')
        ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
        ax.set_xlabel('Element', fontsize=12, fontweight='bold')
        ax.set_title('Top 20 Elements in Dataset', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        output_file = self.output_dir / "03_element_composition.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        logger.info(f"✓ Saved: {output_file}")
        plt.close()
    
    def plot_scatter_relationships(self) -> None:
        """Create scatter plots for key relationships."""
        logger.info("Creating scatter relationship plots...")
        
        relationships = [
            ("band_gap", "formation_energy_per_atom"),
            ("band_gap", "density"),
            ("formation_energy_per_atom", "density"),
            ("volume", "nsites"),
        ]
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        axes = axes.flatten()
        
        for idx, (prop1, prop2) in enumerate(relationships):
            ax = axes[idx]
            
            if prop1 not in self.df.columns or prop2 not in self.df.columns:
                continue
            
            data1 = self.df[prop1].dropna()
            data2 = self.df[prop2].dropna()
            
            # Align indices
            common_idx = data1.index.intersection(data2.index)
            x = self.df.loc[common_idx, prop1]
            y = self.df.loc[common_idx, prop2]
            
            # Plot
            ax.scatter(x, y, alpha=0.5, s=30, color=COLORS[idx % len(COLORS)], edgecolors='black', linewidth=0.5)
            
            # Calculate correlation
            corr = x.corr(y)
            
            ax.set_xlabel(prop1, fontsize=11, fontweight='bold')
            ax.set_ylabel(prop2, fontsize=11, fontweight='bold')
            ax.set_title(f'{prop1} vs {prop2}\n(r={corr:.3f}, n={len(x)})',
                        fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        output_file = self.output_dir / "04_scatter_relationships.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        logger.info(f"✓ Saved: {output_file}")
        plt.close()
    
    def create_all_visualizations(self) -> None:
        """Generate all visualizations."""
        logger.info(f"\n{'='*60}")
        logger.info("Generating Visualizations")
        logger.info(f"{'='*60}\n")
        
        self.plot_property_distributions()
        self.plot_correlation_heatmap()
        self.plot_element_composition()
        self.plot_scatter_relationships()
        
        logger.info(f"\n✓ All visualizations saved to {self.output_dir}")


def create_visualizations(csv_file: str, output_dir: str = "visualizations") -> None:
    """Create visualizations from CSV file."""
    logger.info(f"Loading dataset from {csv_file}...")
    df = pd.read_csv(csv_file)
    
    visualizer = MaterialsVisualizer(df, output_dir)
    visualizer.create_all_visualizations()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python visualize_dataset.py <dataset.csv> [output_dir]")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "visualizations"
    
    create_visualizations(csv_file, output_dir)
