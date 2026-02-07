# 🚀 Quick Start

Get started with Numerai Crypto in 5 minutes!

## Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

## Step 2: Setup API Credentials

Copy the example file:
```bash
cp .env.example .env
```

Edit `.env` with your Numerai credentials:
```
NUMERAI_PUBLIC_ID=your_public_id_here
NUMERAI_SECRET_KEY=your_secret_key_here
NUMERAI_MODEL_ID=your_model_id_here
```

Get credentials from: https://numer.ai/account

## Step 3: Generate Performance Plots

Create visualizations first:

```bash
python generate_plots.py
# or use: jupyter notebook -> generate_plots.ipynb
```

This creates:
- `images/cumulative_return.png`
- `images/feature_importance.png`
- `images/performance_metrics.png` (Sharpe, max drawdown, mean correlation)

## Step 4: Run Production Pipeline

For weekly submissions:

```bash
python src/main.py
# or use: jupyter notebook -> src/main.ipynb
```

## What Happens?
1. ✅ Downloads training data (~500MB, cached)
2. ✅ Engineers features
3. ✅ Trains LightGBM model
4. ✅ Generates predictions
5. ✅ Submits to Numerai

## Troubleshooting

**ModuleNotFoundError:**
```bash
pip install -r requirements.txt
```

**API credentials not found:**
Check your `.env` file exists and has correct values

**Submission failed:**
- Verify MODEL_ID is correct
- Check tournament is open
- Test credentials on numer.ai

---

## Next Steps

1. Monitor performance on https://numer.ai/tournament
2. Experiment with features
3. Improve model based on live results
4. Push to GitHub for your portfolio!

**Good luck!** 🍀

