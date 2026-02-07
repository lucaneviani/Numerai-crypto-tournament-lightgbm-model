"""
Numerai Crypto - Automated Trading Pipeline

This script trains a LightGBM model on historical crypto data and submits
predictions to the Numerai tournament.
"""

import os
import gc
import warnings
from typing import List, Tuple

import pandas as pd
import numpy as np
import lightgbm as lgb
import numerapi

warnings.filterwarnings('ignore')

# Load API credentials from environment
PUBLIC_ID = os.getenv('NUMERAI_PUBLIC_ID')
SECRET_KEY = os.getenv('NUMERAI_SECRET_KEY')
MODEL_ID = os.getenv('NUMERAI_MODEL_ID', '240f5e72-26c8-463e-9b32-16b812e79547')

TARGET_COL = "target_binned_return_20"

# LightGBM hyperparameters - tuned for crypto data
LGB_PARAMS = {
    'n_estimators': 5000,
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

def add_custom_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add custom features to the dataset.
    Includes momentum/volatility ratios, RSI products, and cross-sectional rankings.
    """
    df = df.copy()
    
    # Basic feature combinations
    df['feature_mom_vol_ratio_60'] = df['feature_momentum_60d'] / (df['feature_volatility_60d'] + 0.0001)
    df['feature_rsi_vol_prod_60'] = df['feature_relative_strength_index_60d'] * df['feature_volatility_60d']
    df['feature_bollinger_width_60'] = df['feature_bollinger_60d'] - df['feature_close_avg_60d']
    
    # Cross-sectional rankings - important for relative performance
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
    
    # Feature interactions
    df['feature_div_mom_vol'] = df['feature_momentum_60d_rank'] - df['feature_volume_avg_60d_rank']
    df['feature_risk_adj_mom'] = df['feature_momentum_60d_rank'] / (df['feature_volatility_60d_rank'] + 0.1)
    
    return df


def validate_credentials():
    """Check if API credentials are set."""
    if not PUBLIC_ID or not SECRET_KEY:
        raise ValueError(
            "API credentials not found! Set NUMERAI_PUBLIC_ID and NUMERAI_SECRET_KEY.\n"
            "See README.md for instructions."
        )


def download_and_prepare_training_data(napi):
    """Download and prepare training data with feature engineering."""
    print("\n" + "="*70)
    print("Loading training data...")
    print("="*70)
    
    if not os.path.exists("train.parquet"):
        print("Downloading train.parquet...")
        napi.download_dataset("crypto/v2.0/train.parquet", "train.parquet")
    
    print("Loading dataset...")
    df_train = pd.read_parquet("train.parquet")
    df_train = df_train.sort_values("date")
    
    print("Engineering features...")
    df_train = add_custom_features(df_train)
    
    feature_cols = [col for col in df_train.columns if col.startswith("feature_")]
    print(f"Ready! {len(feature_cols)} features, {len(df_train):,} samples")
    
    return df_train, feature_cols


def train_model(df_train, feature_cols):
    """Train LightGBM on full dataset."""
    print("\n" + "="*70)
    print("Training model...")
    print("="*70)
    print(f"Training on {len(df_train):,} samples")
    
    model = lgb.LGBMRegressor(**LGB_PARAMS)
    model.fit(df_train[feature_cols], df_train[TARGET_COL])
    
    print("Model trained!")
    return model


def generate_live_predictions(napi, model, feature_cols):
    """Generate predictions for current tournament."""
    print("\n" + "="*70)
    print("Making predictions...")
    print("="*70)
    
    napi.download_dataset("crypto/v2.0/live.parquet", "live.parquet")
    df_live = pd.read_parquet("live.parquet")
    print(f"Got {len(df_live)} cryptocurrencies")
    
    # Apply same feature engineering
    df_live = add_custom_features(df_live)
    
    # Quick check for missing columns
    missing = set(feature_cols) - set(df_live.columns)
    if missing:
        raise ValueError(f"Missing columns in live data: {missing}")
    
    print("Generating predictions...")
    live_preds = model.predict(df_live[feature_cols])
    
    submission = pd.DataFrame(index=df_live.index)
    submission['signal'] = live_preds
    
    # Normalize to percentiles [0, 1]
    submission['signal'] = submission['signal'].rank(pct=True)
    submission.index.name = "symbol"
    
    csv_filename = "submission.csv"
    submission.to_csv(csv_filename)
    print(f"Saved {csv_filename}")
    
    print("\nTop 3 predictions (bullish):")
    print(submission.sort_values("signal", ascending=False).head(3))
    
    return submission


def submit_predictions(napi, csv_filename="submission.csv"):
    """Upload predictions to Numerai."""
    print("\n" + "="*70)
    print("Submitting to Numerai...")
    print("="*70)
    
    try:
        submission_id = napi.upload_predictions(file_path=csv_filename, model_id=MODEL_ID)
        print(f"Success! Submission ID: {submission_id}")
    except Exception as e:
        print(f"Upload failed: {e}")
        raise


def main():
    """Run the full pipeline."""
    validate_credentials()
    
    napi = numerapi.CryptoAPI(public_id=PUBLIC_ID, secret_key=SECRET_KEY)
    
    # Download and train
    df_train, feature_cols = download_and_prepare_training_data(napi)
    model = train_model(df_train, feature_cols)
    
    # Free some memory
    del df_train
    gc.collect()
    
    # Predict and submit
    generate_live_predictions(napi, model, feature_cols)
    submit_predictions(napi)
    
    print("\nDone!")


if __name__ == "__main__":
    main()
