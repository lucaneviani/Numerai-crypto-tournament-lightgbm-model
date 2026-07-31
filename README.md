# Numerai Crypto Machine Learning Pipeline

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Machine learning pipeline developed for the [Numerai Crypto](https://numer.ai/tournament) tournament, focused on financial signal generation through automated feature engineering, LightGBM modeling, and automated prediction submission.

The project implements an end-to-end workflow covering data preparation, feature construction, model training, evaluation, and API-based submission.


---

# Model Performance

## Performance Metrics

![Performance Metrics](images/performance_metrics.png)

Model evaluation is performed on out-of-sample data using Numerai's scoring framework, measuring predictive correlation, risk-adjusted performance, and portfolio behavior.


## Cumulative Performance

![Cumulative Return](images/cumulative_return.png)

The cumulative performance analysis highlights the model's ability to generate consistent predictive signals across different market conditions.


## Feature Importance Analysis

![Feature Importance](images/feature_importance.png)

The most relevant features include momentum indicators, volatility signals, and cross-sectional ranking factors commonly used in quantitative modeling.


---

# Project Structure

```
numerai-crypto-portfolio/
├── src/
│   ├── main.ipynb               # Training and submission workflow
│   └── main.py                  # Automated pipeline execution
├── notebooks/                   # Exploratory analysis
├── images/                      # Evaluation plots
├── generate_plots.ipynb         # Visualization notebook
├── generate_plots.py            # Visualization script
├── requirements.txt             # Python dependencies
├── .gitignore
├── .env.example                 # API configuration template
└── README.md
```


---

# Key Components

## Feature Engineering

The pipeline includes domain-driven feature construction:

- Momentum and volatility transformations
- Risk-adjusted return indicators
- Cross-sectional ranking features
- Interaction features capturing relationships between market signals


## Machine Learning Pipeline

The modeling workflow includes:

- LightGBM gradient boosting model
- Training on historical Numerai Crypto data
- Temporal data handling to preserve market chronology
- Model inference on live tournament data


## Reproducibility and Automation

The project follows production-oriented practices:

- API credentials managed through environment variables
- Sensitive files excluded through `.gitignore`
- Modular code organization
- Automated weekly prediction generation


## Submission Workflow

Integrated Numerai API workflow:

- Generates tournament predictions
- Validates submission format
- Exports prediction files locally
- Uploads predictions automatically


---

# Installation

## Requirements

Python 3.9+


## Setup

### Clone the repository

```bash
git clone https://github.com/yourusername/numerai-crypto-portfolio.git
cd numerai-crypto-portfolio
```


### Install dependencies

```bash
pip install -r requirements.txt
```


### Configure API credentials

Copy the environment template:

```bash
cp .env.example .env
```

Configure:

```env
NUMERAI_PUBLIC_ID=your_public_id_here
NUMERAI_SECRET_KEY=your_secret_key_here
NUMERAI_MODEL_ID=your_model_id_here
```

Credentials can be obtained from:

https://numer.ai/account


**Note:** Never commit the `.env` file to version control.


---

# Usage

## Run the Pipeline

The project can be executed either interactively through Jupyter Notebook or directly as a Python script.


### Jupyter Notebook

```bash
jupyter notebook
```

Open:

```
src/main.ipynb
```

and run all cells.


### Python Script

```bash
python src/main.py
```


The pipeline performs:

1. Download of Numerai training data
2. Feature engineering
3. LightGBM model training
4. Retrieval of live tournament data
5. Prediction generation
6. Submission through Numerai API


---

# Generate Visualizations

Create evaluation plots with:

```bash
python generate_plots.py
```

Generated outputs:

```
images/
├── cumulative_return.png
├── feature_importance.png
└── performance_metrics.png
```


---

# Model Configuration

**Prediction Target**

```
target_binned_return_20
```

Forward 20-bar return prediction target.


**Algorithm**

LightGBM Gradient Boosting


**Main Hyperparameters**

| Parameter | Value |
|---|---:|
| n_estimators | 5000 |
| learning_rate | 0.01 |
| max_depth | 5 |
| extra_trees | True |
| colsample_bytree | 0.8 |


## Validation Strategy

Evaluation is performed using:

- Local temporal train/test split
- Numerai live tournament scoring across eras


---

# Future Improvements

Potential extensions:

- Ensemble models (XGBoost, neural networks)
- Additional market feature engineering
- Experiment tracking with MLflow
- Containerized deployment with Docker
- Automated model retraining pipeline


---

# Resources

- [Numerai Crypto Documentation](https://docs.numer.ai/numerai-crypto/crypto-overview)
- [LightGBM Documentation](https://lightgbm.readthedocs.io/)
- [Numerapi Client](https://github.com/uuazed/numerapi)


---

# Disclaimer

This project is developed for educational and research purposes.

Cryptocurrency markets involve significant uncertainty and risk. Historical model performance does not guarantee future results.


---

# License

MIT License. See [LICENSE](LICENSE) for details.
