# SIADS699_Capstone_MatchPoint

MatchPoint is a dating recommendation tool using OkCupid profile essays. We use `essay9` to extract preferences and `essay0–8` to understand users. SBERT shortlists candidates, and DeBERTa checks whether both people's preferences are supported.

To access the MatchPooint App visit this site: https://lovable.dev/preview/P32r8MSlGxY8L7zLUm1C9dwFGuI3cM2b


| Column | Original Prompt |
|---|---|
| essay0 | My self summary |
| essay1 | What I’m doing with my life |
| essay2 | I’m really good at |
| essay3 | The first thing people usually notice about me |
| essay4 | Favorite books, movies, shows, music, and food |
| essay5 | The six things I could never do without |
| essay6 | I spend a lot of time thinking about |
| essay7 | On a typical Friday night I am |
| essay8 | The most private thing I am willing to admit |
| essay9 | You should message me if... |

## Data Access and Usage

The OkCupid dataset was originally published by Kim and Escobedo-Land (2015) and revised in 2021 to address privacy concerns. It originally contains 59,946 profiles from the San Francisco area.

- **Access:** [Original GitHub repository](https://github.com/rudeboybert/JSE_OkCupid). Cleaned data is included in `data/processed/`.
- **Permission:** OkCupid granted the authors permission to use the dataset under the condition that it remains public, as stated in the [revised dataset codebook](https://github.com/rudeboybert/JSE_OkCupid/blob/master/okcupid_codebook_revised.txt#L8) and the [original paper's Acknowledgements section](https://github.com/rudeboybert/JSE_OkCupid/blob/master/JSE_revised.Rnw). No separate dataset license is specified.
- **Privacy:** Usernames are excluded. Links and email addresses are removed during preprocessing.
- **Citations:**
	- Kim, A. Y., & Escobedo-Land, A. (2015). [OkCupid Profile Data for Introductory Statistics and Data Science Courses](https://doi.org/10.1080/10691898.2015.11889737).
	- [2021 publication addressing the OkCupid dataset](https://doi.org/10.1080/26939169.2021.1930812).

## Repository Structure

- `data/processed/`: Cleaned OkCupid data.
- `notebooks/`: Data preparation, modeling, and evaluation.
- `model_outputs/`: Saved model and evaluation outputs.
- `model_outputs/review/`: Human ratings and scoring experiments.
- `model_outputs/llm_judge/`: LLM judge evaluation results.
- `model_outputs/llm_labels/`: Additional judge experiments and full-pool rankings.
- `model_outputs/web/`: Human review templates.
- `figures/`: Evaluation figures.
- `requirements.txt`: Python dependencies.
- `flowcharts/`: Main workflow, file flow and logic flowchart per notebook.

## Setup

Use Python 3.12 and run from the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdir -p model_outputs
ln -s ../model_outputs notebooks/model_outputs
jupyter notebook notebooks/
```

The symbolic link allows all notebooks to access the same output folder.

The spaCy model is included. Notebooks 07, 08a and 09 download SBERT and DeBERTa as needed (about 2 GB). A GPU is recommended. PyTorch 2.15 requires Apple silicon on Mac and macOS 15 or newer for GPU acceleration.

## Notebooks

Run notebooks in the following order:

| Notebook | Purpose |
|---|---|
| `01_data_processing.ipynb` | Cleans raw S3 data. Skip if using included processed data. Otherwise, AWS read access is required. |
| `02_exploratory_data_analysis.ipynb` | Explores profiles and essays. |
| `03_EDA_for_Modeling.ipynb` | Guides model and metric selection. |
| `04_prepare_modeling_data.ipynb` | Splits data, removes identifiers, extracts preferences and prepares evidence. |
| `07_reciprocal_recommendation.ipynb` | SBERT retrieval and reciprocal DeBERTa ranking. |
| `08_human_review.ipynb` | Generates review pages and evaluates human ratings. |
| `08a_settings_and_scoring.ipynb` | Tests ranking settings and scoring methods. Runs 08 automatically. |
| `08b_llm_ranking_evaluation.ipynb` | Evaluates LLM judges against human ratings. |
| `08c_llm_labels_for_everyone.ipynb` | Tests cheaper LLM judges and runs full-pool DeBERTa ranking. |
| `08d_system_evaluation.ipynb` | Evaluates system performance and limitations. Runs 08a and reads 08c outputs. |
| `09_matching_api.ipynb` | Matches new users using functions from 04 and 07. |
| `10_method_checks.ipynb` | Checks reliability and reproducibility. Runs 08d automatically. |

## Evaluation and Reproducibility

The notebooks reuse saved files in `model_outputs/` when they exist. Keep the following files to reproduce the evaluation, since rerunning the notebooks cannot recreate them:

- `model_outputs/query_people_validation.csv`: The 30 query users that were rated. A new sample would pick different users.
- `model_outputs/review/*_key.csv` and `ranking_assignment.csv`: Review item mappings.
- `model_outputs/review/*_answers*.csv`: Original human ratings.
- `model_outputs/review/nli_models_rated.csv`: NLI model scores for the reviewed sentence pairs.
- `model_outputs/llm_judge/judgments.jsonl`: Saved LLM responses.
- `model_outputs/llm_labels/deberta_top5.csv` and `deberta_top5_details.csv`: Full-pool rankings (about 10 hours to rerun).
- `model_outputs/web/*review_template.html`: Human review templates.

Note: `model_outputs/people.parquet`, the master profile table (57,797 profiles, 156 MB), is excluded due to GitHub's file size limit. It can be reproduced by running notebook 04 and is required by downstream recommendation and evaluation notebooks. Other files in `model_outputs/` can be recreated by rerunning notebooks 04, 07, 08, 08a–08d and 10.