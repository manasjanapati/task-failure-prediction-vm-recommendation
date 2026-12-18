# Early Task Failure Prediction and Resource-Aware VM Recommendation

When a user submits an HPC job, can we predict, **at submission time**, whether it will fail and how much memory and runtime it really needs, and then recommend a cheaper VM that still fits?

Built on six months (January–June 2024) of anonymized Slurm accounting data from the IN2P3 Computing Center: **23.5 million jobs**, of which **22.8 million** have one of the four predicted outcomes (completed, failed, timeout, out-of-memory).

## Two evaluation setups

| Setup | Split | What it shows |
|---|---|---|
| **Classroom** | Stratified random split over all six months | Upper bound: jobs from the same days are in train and test |
| **Realistic** | Train January–April, choose settings on May, **test once on all of June** | What a deployed model would see: future jobs and a changing workload |

All features are known at submission time. History features (the user's last 20 finished jobs, and earlier jobs with the same settings) use only jobs that **ended before** the new job was submitted, so no future information leaks in. Columns known only after the job (e.g. `totalcpu`) are excluded.

## Results

**Failure prediction** (4 classes, 3.2 million June test jobs, realistic setup)

| Model | Macro F1 | Accuracy |
|---|---:|---:|
| Last-state baseline (repeat the last same-settings outcome) | 0.539 | – |
| **XGBoost, 4M training jobs, threshold tuning on May** | **0.599** | 0.929 |
| Same, 2 classes (completed / not completed) | 0.852 | – |

Classroom setup: macro F1 0.836, which shows how much a random split overstates performance.

**Resource prediction** (completed jobs, test on June, R² on the log scale)

| Target | History baseline | Best model | Within 2× of true |
|---|---:|---:|---:|
| Runtime (`elapsed`) | 0.616 | **0.772** | 68% |
| Peak memory (`maxrss`) | 0.610 | **0.738** | 79% |

Best model: average of LightGBM (Huber loss), CatBoost and HistGradientBoosting, with history and share-of-request features.

**VM recommendation** (realistic setup, same completed jobs for every policy)

| Policy | Cost vs. the user's request | Completed jobs that fit their VM |
|---|---:|---:|
| User's own request | 100% | 100% |
| Simple history rule | 12.4% | – |
| **ML recommendation (predicted need × safety margin chosen on May)** | **4.3%** | 92.2% |
| Best possible (true usage) | 2.8% | 100% |

Users request far more than they use (the median job uses 8.6% of its time limit and about half its memory), so right-sizing removes most of the booked cost. **Prices are assumed** (a simple per-vCPU/GB/GPU price list), and cost means booked cost, not a measured cloud bill. The trade-off is stated openly: with a 95% fit target, 5–8% of completed jobs would need a rerun on a bigger VM.

## What helped, and what did not

- **Helped:** history features (+0.09–0.11 macro F1; up to +0.26 R²), log target for regression, gradient boosting, threshold tuning on validation data, and **newer** training data (adding May beat 160× more January–April data).
- **Did not help:** SMOTENC, class weights, stacking, feature selection, daily retraining, more data from the same old months.

## Repository

| Notebook | Contents |
|---|---|
| `Notebooks/EDA_6Months.ipynb` | Class balance, drift by month, skew, missing memory, request vs. use, leakage check |
| `Notebooks/Slurm_Classification_All_Experiments.ipynb` | 12 classifiers × default / tuned / imbalance handling / data size, both setups |
| `Notebooks/Slurm_Regression_All_Experiments.ipynb` | Runtime and memory regression, both setups, up to all jobs |
| `Notebooks/VM_Recommendation.ipynb` | End-to-end: failure gate → resource prediction → safety margin → cheapest fitting VM |
| `Scripts/combine_data.py` | Combines the monthly TSV files |

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Put the six monthly files at `Data/Datasets/01.tsv` … `06.tsv`, then run the notebooks from the `Notebooks/` folder. Each notebook has an "Experiment sizes" section to shrink the runs on smaller machines.

**Data:** the [CC-IN2P3 2024 Workload Dataset](https://doi.org/10.5281/zenodo.18668107) (Slurm accounting logs of the IN2P3 Computing Center, Lyon), by G. Cochard and B. Simon, described in [arXiv:2606.05914](https://arxiv.org/abs/2606.05914). Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This project uses January–June 2024 (`01.tsv.tar.gz` … `06.tsv.tar.gz` from Zenodo, extracted into `Data/Datasets/`). Users and accounts are already anonymized (`user0001`, `account001`). The data is not included in this repository.

## Limitations

- CPUs and GPUs are not predicted (they are only known after the job), so the VM keeps the requested CPUs and GPUs.
- Out-of-memory and timeout are rare (0.3% and 1.7%) and stay hard to predict for a future month.
- Runtime for timeouts and memory for out-of-memory jobs are lower bounds, not true demand; regression uses completed jobs only.
- A margin chosen on May gives 92% fit on June instead of the 95% target, so monthly retraining and re-tuning are needed.
