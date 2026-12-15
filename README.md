# SIADS699_Capstone_MatchPoint

MatchPoint is a dating recommendation tool built using OkCupid profile essays. We use essay 9 to understand what people are looking for and essays 0–8 to learn about them. The goal is to find matches that work for both people.

To access the MatchPooint App visit this site:
https://lovable.dev/preview/P32r8MSlGxY8L7zLUm1C9dwFGuI3cM2b

## What’s in this repo

- `data/processed/`: cleaned OkCupid and PANDORA data
- `notebooks/`: data processing, analysis, modeling and API
- `figures/`: report figures
- `model_outputs/`: outputs from notebooks 04 and 07
- `requirements.txt`: Python dependencies

## Setup

To get started, use Python 3.12 and run:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook notebooks/
```

The spaCy model is already included. The first time you run notebooks 07 and 09, they download SBERT and DeBERTa (about 2 GB total). We recommend using a GPU to speed things up. Note that on Mac, torch 2.15 requires Apple silicon and macOS 14 or newer.

## Notebooks

Here’s what each notebook does. Run them in the order below:

| Notebook | Purpose |
|---|---|
| `01_data_processing.ipynb` | Cleans the raw data from S3. You can skip this if you use the included processed data. Otherwise, you need AWS read access. |
| `02_exploratory_data_analysis.ipynb` | Explores profiles, essays and PANDORA data. |
| `03_EDA_for_Modeling.ipynb` | Explores the data further to help us choose our models and evaluation metrics. |
| `04_prepare_modeling_data.ipynb` | Splits data by duplicate groups, removes links and emails, extracts preferences with spaCy and prepares evidence sentences. |
| `07_reciprocal_recommendation.ipynb` | Uses SBERT to find potential matches and DeBERTa to check preferences both ways for 30 validation users. Run 04 first. |
| `09_matching_api.ipynb` | Returns matches for new users using functions from 04 and 07 directly. |

Notebook 04 takes about 10 minutes. Notebook 07 takes about 10 minutes on a GPU but may take hours on a CPU.

## Matching API

By default, notebook 09 starts a local demo using fictional profiles at `http://127.0.0.1:8009` by default. It supports `GET /questions` and `POST /match`. The last cell stops the server.

| Environment variable | Description |
|---|---|
| `MATCHPOINT_MODE` | `notebook` (default), `lambda` or `server` |
| `MATCHPOINT_DATABASE` | Local profile folder or S3 path |
| `MATCHPOINT_CODE` | Folder containing notebooks 04 and 07 (default: current folder) |
| `MATCHPOINT_CACHE` | Local cache folder (default: system temp folder) |
| `MATCHPOINT_SHORTLIST` | Number of candidates checked by DeBERTa (default: 90) |
| `HOST`, `PORT` | Server settings (default port: 8009) |

If you want to deploy the API, keep notebooks 04 and 07 in the same folder as the exported script:

```bash
cd notebooks
jupyter nbconvert --to script 09_matching_api.ipynb --output matching_api
MATCHPOINT_MODE=server MATCHPOINT_DATABASE=s3://your-bucket/matchpoint python matching_api.py
```

S3 requires `boto3` and AWS list, read and write permissions. For AWS Lambda, set `MATCHPOINT_MODE=lambda` and use `matching_api.lambda_handler`.
