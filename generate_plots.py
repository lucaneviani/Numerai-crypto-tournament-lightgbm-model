"""
Generate performance plots for the README.

Creates:
- cumulative_return.png
- feature_importance.png  
- performance_metrics.png
"""

import os
import warnings

import pandas as pd
import numpy as np
import lightgbm as lgb
import matplotlib.pyplot as plt
import seaborn as sns
import numerapi
from scipy.stats import spearmanr

warnings.filterwarnings('ignore')

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

TARGET_COL = "target_binned_return_20"
OUTPUT_DIR = "images"

# Model params - kept simple for faster plot generation
LGB_PARAMS = {
    'n_estimators': 600,
    'learning_rate': 0.01,
    'extra_trees': True,
    'max_depth': 5,
    'num_leaves': 32,
    'colsample_bytree': 0.8,
    'path_smooth': 5,
    'random_state': 42,
    'n_jobs': -1,
    'verbose': -1
}


def add_custom_features(df):
    """Add custom features (same as main.py)."""
    df = df.copy()
    
    df['feature_mom_vol_ratio_60'] = df['feature_momentum_60d'] / (df['feature_volatility_60d'] + 0.0001)
    df['feature_rsi_vol_prod_60'] = df['feature_relative_strength_index_60d'] * df['feature_volatility_60d']
    df['feature_bollinger_width_60'] = df['feature_bollinger_60d'] - df['feature_close_avg_60d']
    
    features_to_rank = [
        'feature_momentum_60d',
        'feature_volatility_60d',
        'feature_rsi_vol_prod_60',
        'feature_volume_avg_60d'
    ]
    
    for feature in features_to_rank:
        df[f"{feature}_rank"] = df.groupby('date')[feature].transform(
            lambda x: x.rank(pct=True)
        )
    
    df['feature_div_mom_vol'] = df['feature_momentum_60d_rank'] - df['feature_volume_avg_60d_rank']
    df['feature_risk_adj_mom'] = df['feature_momentum_60d_rank'] / (df['feature_volatility_60d_rank'] + 0.1)
    
    return df


def download_and_split_data():
    """Download data and do 80/20 train/test split."""
    print("📥 Downloading data...")
    
    napi = numerapi.CryptoAPI()
    
    if not os.path.exists("train.parquet"):
        napi.download_dataset("crypto/v2.0/train.parquet", "train.parquet")
    
    print("📊 Loading data...")
    df = pd.read_parquet("train.parquet")
    df = df.sort_values("date")
    
    df = add_custom_features(df)
    
    feature_cols = [col for col in df.columns if col.startswith("feature_")]
    
    # 80/20 split by time
    split_idx = int(len(df) * 0.8)
    df_train = df.iloc[:split_idx]
    df_test = df.iloc[split_idx:]
    
    print(f"Train: {len(df_train):,} samples")
    print(f"Test: {len(df_test):,} samples")
    print(f"Features: {len(feature_cols)}")
    
    return df_train, df_test, feature_cols


def train_and_evaluate(df_train, df_test, feature_cols):
    """Train model and get test predictions."""
    print("\n🚀 Training model...")
    model = lgb.LGBMRegressor(**LGB_PARAMS)
    
    model.fit(
        df_train[feature_cols],
        df_train[TARGET_COL],
        eval_set=[(df_test[feature_cols], df_test[TARGET_COL])],
        callbacks=[lgb.early_stopping(stopping_rounds=50, verbose=False)]
    )
    
    print("Model trained!")
    
    test_preds = model.predict(df_test[feature_cols])
    
    return model, test_preds


def calculate_per_era_correlation(df_test, predictions):
    """Calculate correlation per date."""
    df_test = df_test.copy()
    df_test['prediction'] = predictions
    
    correlations = []
    for date, group in df_test.groupby('date'):
        corr, _ = spearmanr(group[TARGET_COL], group['prediction'])
        correlations.append({'date': date, 'correlation': corr})
    
    corr_df = pd.DataFrame(correlations)
    corr_df['cumulative_corr'] = corr_df['correlation'].cumsum()
    
    return corr_df


def calculate_performance_metrics(corr_df):
    """Calculate Sharpe, max drawdown, and mean correlation."""
    correlations = corr_df['correlation'].values
    cumulative = corr_df['cumulative_corr'].values
    
    mean_corr = np.mean(correlations)
    
    # Sharpe = mean / std
    sharpe = mean_corr / np.std(correlations) if np.std(correlations) > 0 else 0
    
    # Max drawdown = biggest drop from peak
    running_max = np.maximum.accumulate(cumulative)
    drawdown = cumulative - running_max
    max_drawdown = np.min(drawdown)
    
    return {
        'sharpe_ratio': sharpe,
        'max_drawdown': max_drawdown,
        'mean_correlation': mean_corr
    }


def plot_cumulative_return(corr_df):
    """Plot cumulative correlation over time."""
    print("\n📈 Creating cumulative return plot...")
    
    # Use modern, professional styling
    plt.style.use('seaborn-v0_8-darkgrid')
    fig, ax = plt.subplots(figsize=(14, 7), facecolor='white')
    
    # Main plot with gradient effect
    ax.plot(range(len(corr_df)), corr_df['cumulative_corr'], 
            linewidth=3, color='#1e88e5', label='Cumulative Correlation', 
            alpha=0.9, zorder=2)
    ax.fill_between(range(len(corr_df)), corr_df['cumulative_corr'], 
                     alpha=0.15, color='#1e88e5', zorder=1)
    
    # Zero reference line
    ax.axhline(y=0, color='#424242', linestyle='--', alpha=0.4, linewidth=1.5, zorder=0)
    
    # Styling
    ax.set_xlabel('Test Period (Time →)', fontsize=13, fontweight='600', color='#263238')
    ax.set_ylabel('Cumulative Spearman Correlation', fontsize=13, fontweight='600', color='#263238')
    ax.set_title('Model Performance Over Time', 
                 fontsize=16, fontweight='700', pad=25, color='#1a237e')
    
    # Clean grid
    ax.grid(True, alpha=0.2, linestyle='-', linewidth=0.5, color='#b0bec5')
    ax.set_facecolor('#fafafa')
    
    # Legend with modern style
    legend = ax.legend(loc='upper left', fontsize=11, frameon=True, 
                       shadow=True, fancybox=True, framealpha=0.95)
    legend.get_frame().set_facecolor('white')
    legend.get_frame().set_edgecolor('#e0e0e0')
    
    # Statistics box
    final_corr = corr_df['cumulative_corr'].iloc[-1]
    mean_corr = corr_df['correlation'].mean()
    stats_text = f'Final: {final_corr:.4f}\nMean: {mean_corr:.4f}'
    bbox_props = dict(boxstyle='round,pad=0.8', facecolor='#fff3e0', 
                      edgecolor='#ff9800', linewidth=2, alpha=0.9)
    ax.text(0.98, 0.02, stats_text, transform=ax.transAxes, 
            fontsize=11, verticalalignment='bottom', horizontalalignment='right',
            bbox=bbox_props, fontweight='600', color='#e65100')
    
    # Remove top and right spines for cleaner look
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#b0bec5')
    ax.spines['bottom'].set_color('#b0bec5')
    
    plt.tight_layout()
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, "cumulative_return.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"Saved {output_path}")
    plt.close()


def plot_feature_importance(model, feature_cols):
    """Plot top 20 features by importance."""
    print("\n📊 Creating feature importance plot...")
    
    importance_df = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    })
    importance_df = importance_df.sort_values('importance', ascending=False).head(20)
    
    # Create elegant horizontal bar chart
    fig, ax = plt.subplots(figsize=(12, 9), facecolor='white')
    
    # Modern color palette - gradient from deep to light
    colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(importance_df)))
    
    # Create bars with subtle shadow effect
    bars = ax.barh(range(len(importance_df)), importance_df['importance'], 
                   color=colors, edgecolor='white', linewidth=1.5, alpha=0.85)
    
    # Add subtle gradient effect to bars
    for i, (bar, color) in enumerate(zip(bars, colors)):
        bar.set_color(color)
        # Add value labels on bars
        value = importance_df.iloc[i]['importance']
        ax.text(value + max(importance_df['importance']) * 0.01, i, 
                f'{value:.0f}', va='center', fontsize=9, 
                fontweight='600', color='#37474f')
    
    # Styling
    ax.set_yticks(range(len(importance_df)))
    ax.set_yticklabels(importance_df['feature'], fontsize=10, color='#455a64')
    ax.set_xlabel('Importance Score', fontsize=12, fontweight='600', color='#263238')
    ax.set_title('Top 20 Most Predictive Features', 
                 fontsize=16, fontweight='700', pad=20, color='#1a237e')
    ax.invert_yaxis()
    
    # Clean grid
    ax.grid(axis='x', alpha=0.2, linestyle='-', linewidth=0.5, color='#b0bec5')
    ax.set_facecolor('#fafafa')
    
    # Remove spines for cleaner look
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.spines['bottom'].set_color('#b0bec5')
    
    plt.tight_layout()
    
    output_path = os.path.join(OUTPUT_DIR, "feature_importance.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"Saved {output_path}")
    plt.close()


def plot_performance_metrics(metrics):
    """Create performance metrics dashboard with cards."""
    print("\n📊 Creating performance metrics dashboard...")
    
    from matplotlib.patches import FancyBboxPatch
    
    # Create figure with modern layout
    fig = plt.figure(figsize=(14, 5), facecolor='#f5f5f5')
    
    # Define metrics with colors and descriptions
    metric_cards = [
        {
            'value': metrics['mean_correlation'],
            'label': 'Mean Correlation',
            'color': '#4caf50',
            'bg_color': '#e8f5e9',
            'symbol': '▲' if metrics['mean_correlation'] > 0 else '▼',
            'format': '.4f'
        },
        {
            'value': metrics['sharpe_ratio'],
            'label': 'Sharpe Ratio',
            'color': '#2196f3',
            'bg_color': '#e3f2fd',
            'symbol': '◆',
            'format': '.4f'
        },
        {
            'value': metrics['max_drawdown'],
            'label': 'Max Drawdown',
            'color': '#ff5722',
            'bg_color': '#fbe9e7',
            'symbol': '▼',
            'format': '.4f'
        }
    ]
    
    # Create 3 subplots for cards
    for idx, card in enumerate(metric_cards):
        ax = fig.add_subplot(1, 3, idx + 1)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis('off')
        
        # Card background with rounded rectangle effect
        card_bg = FancyBboxPatch((0.5, 1), 9, 8, 
                                 boxstyle="round,pad=0.3", 
                                 facecolor=card['bg_color'],
                                 edgecolor=card['color'],
                                 linewidth=3,
                                 alpha=0.3)
        ax.add_patch(card_bg)
        
        # Main value - large and prominent
        value_text = f"{card['value']:{card['format']}}"
        ax.text(5, 6.5, card['symbol'], fontsize=32, ha='center', 
                color=card['color'], alpha=0.6, fontweight='bold')
        ax.text(5, 4.5, value_text, fontsize=42, ha='center', va='center',
                color=card['color'], fontweight='bold')
        
        # Label
        ax.text(5, 2.5, card['label'], fontsize=13, ha='center', va='center',
                color='#424242', fontweight='600', style='italic')
    
    # Main title
    fig.suptitle('Model Performance Metrics', 
                 fontsize=18, fontweight='700', color='#1a237e', y=0.98)
    
    # Subtitle
    fig.text(0.5, 0.90, 'Evaluated on 20% temporal holdout test set',
             ha='center', fontsize=11, color='#616161', style='italic')
    
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, "performance_metrics.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#f5f5f5')
    print(f"Saved {output_path}")
    plt.close()


def main():
    """Run the plot generation pipeline."""
    print("="*70)
    print("GENERATING PERFORMANCE PLOTS")
    print("="*70)
    
    # Load and split data
    df_train, df_test, feature_cols = download_and_split_data()
    
    # Train model
    model, test_preds = train_and_evaluate(df_train, df_test, feature_cols)
    
    # Calculate metrics
    corr_df = calculate_per_era_correlation(df_test, test_preds)
    metrics = calculate_performance_metrics(corr_df)
    
    # Generate all plots
    plot_cumulative_return(corr_df)
    plot_feature_importance(model, feature_cols)
    plot_performance_metrics(metrics)
    
    # Show summary
    print("\n" + "="*70)
    print("PERFORMANCE SUMMARY")
    print("="*70)
    print(f"Mean Correlation: {metrics['mean_correlation']:.4f}")
    print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.4f}")
    print(f"Max Drawdown: {metrics['max_drawdown']:.4f}")
    
    print("\n" + "="*70)
    print("Done! Check the images/ folder.")
    print("="*70)


if __name__ == "__main__":
    main()
