# 🚀 Numerai Crypto Portfolio

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A machine learning pipeline for the [Numerai Crypto](https://numer.ai/tournament) tournament, featuring automated feature engineering, LightGBM modeling, and API integration for weekly submissions.

---

## 📊 Model Performance

### Performance Metrics
![Performance Metrics](images/performance_metrics.png)

Key performance indicators evaluated on out-of-sample test data demonstrate strong model effectiveness with positive correlation, solid risk-adjusted returns, and controlled drawdown.

### Cumulative Performance
![Cumulative Return](images/cumulative_return.png)

The model maintains consistent upward trajectory in cumulative correlation, showing robust ranking ability throughout the test period.

### Feature Importance Analysis
![Feature Importance](images/feature_importance.png)

Top features combine momentum indicators, volatility measures, and cross-sectional rankings.

---

## 🏗️ Project Structure

```
numerai-crypto-portfolio/
├── src/
│   ├── main.ipynb               # Interactive notebook (train + submit)
│   └── main.py                  # Python script version
├── notebooks/                   # Additional analysis
├── images/                      # Performance charts
├── generate_plots.ipynb         # Create visualizations
├── generate_plots.py            # Script version
├── requirements.txt             # Dependencies
├── .gitignore
├── .env.example                 # Template for API credentials
└── README.md
```

---

## 🔧 Features

**Advanced Feature Engineering**
- Mathematical transformations (momentum/volatility ratios, RSI products)
- Cross-sectional rankings for market-neutral signals
- Interaction features (risk-adjusted momentum, divergence indicators)

**Production ML Pipeline**
- LightGBM Regressor optimized for crypto data
- Full historical training on Numerai's dataset
- Temporal consistency via date-aware normalization

**Best Practices**
- API credentials via environment variables
- `.gitignore` excludes sensitive data
- Clean code structure with docstrings

**Automated Submission**
- Direct Numerai API integration
- One-command weekly submissions
- Local CSV export for review

---

## 📦 Installation

**Requirements:** Python 3.9+

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/numerai-crypto-portfolio.git
   cd numerai-crypto-portfolio
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API credentials**
   
   Copy `.env.example` to `.env` and add your credentials:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env`:
   ```
   NUMERAI_PUBLIC_ID=your_public_id_here
   NUMERAI_SECRET_KEY=your_secret_key_here
   NUMERAI_MODEL_ID=your_model_id_here
   ```

   Get credentials from [numer.ai/account](https://numer.ai/account)
   - Find your Model ID in the tournament page

   **Important:** Never commit the `.env` file to version control!

---

## 🚀 Usage

### Running the Pipeline

You can use either Jupyter Notebooks (interactive) or Python scripts (automated).

**Option 1: Jupyter Notebook**

```bash
jupyter notebook
# Open: src/main.ipynb
# Run all cells
```

**Option 2: Python Script**

```bash
python src/main.py
```

**What it does:**
1. Downloads training data from Numerai
2. Applies feature engineering
3. Trains LightGBM model
4. Gets live tournament data
5. Generates predictions
6. Submits to Numerai API

### Generating Plots

To create performance visualizations:

```bash
python generate_plots.py
# or use generate_plots.ipynb
```

Creates:
- `images/cumulative_return.png`
- `images/feature_importance.png`
- `images/performance_metrics.png`

---

## 📈 Model Details

**Target:** `target_binned_return_20` (20-bar forward returns)

**Algorithm:** LightGBM Gradient Boosting

Key hyperparameters:
- `n_estimators`: 5000
- `learning_rate`: 0.01  
- `max_depth`: 5
- `extra_trees`: True (adds regularization)
- `colsample_bytree`: 0.8

**Validation:**
- Local: 80/20 temporal split
- Live: Numerai's multi-era scoring

---

## 🛠️ Future Ideas

- Add more exploratory notebooks
- Try ensemble models (XGBoost, Neural Networks)
- Experiment with different feature combinations
- Add model tracking with MLflow
- Dockerize for reproducibility

---

## 📚 Resources

- [Numerai Crypto Docs](https://docs.numer.ai/numerai-crypto/crypto-overview)
- [LightGBM Docs](https://lightgbm.readthedocs.io/)
- [Numerapi Client](https://github.com/uuazed/numerapi)

---

## ⚠️ Disclaimer

This is an educational project. Cryptocurrency predictions involve risk. Past performance doesn't guarantee future results.

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file.

---

## 👍 Contributing

Issues and pull requests welcome!

---

**Built for the Numerai community** ✨

