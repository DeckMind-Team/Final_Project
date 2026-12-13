# ml/ – recommendation models and evaluation (Reut)

```
ml/
├─ engine/          what the backend imports
│   recommender.py      stable entry point (points at baseline.py today)
│   baseline.py         SQL co-occurrence baseline (Ziv)
│   item2vec_engine.py  same signature, uses ml/models/item2vec.npz
├─ preprocessing/   decks.py (load export CSV + ban lists), splits.py (Jaccard groups, grouped/time
│                   split, masking), synthetic.py (fake decks for tests only)
├─ training/        baselines.py (popularity, co-occurrence, archetype), item2vec.py, train_item2vec.py
├─ evaluation/      metrics.py, significance.py, evaluate.py (harness), error_analysis.py
├─ clustering/      cluster_decks.py (Item2Vec deck vectors → UMAP/PCA → HDBSCAN)
├─ models/          trained model files (gitignored or DVC)
├─ results/         one folder per run
└─ tests/           pytest, synthetic data, no database
```

## Setup

```powershell
pip install -r ml/requirements.txt          # core
pip install -r ml/requirements-extra.txt    # gensim, umap-learn, hdbscan - for the report runs
```

## Report runs (from the repo root)

```powershell
# 0. data from the database (David's export)
python etl/loaders/export_decks.py data/exports/decks_export.csv --cards data/exports/cards_export.csv

# 1. HF community sample, grouped split
python -m ml.evaluation.evaluate --decks data/exports/decks_export.csv --source "Hugging Face yugioh-decks" `
    --split grouped --seeds 5 --tune --models popularity cooccurrence archetype item2vec item2vec_hybrid `
    --out ml/results/hf_grouped

# 2. dated TCG tournaments, time split (main result)
python -m ml.evaluation.evaluate --decks data/exports/decks_export.csv --source "<TCG source name>" `
    --banlist data/raw/banlists.csv --split time --seeds 5 --tune `
    --models popularity cooccurrence archetype item2vec item2vec_hybrid --out ml/results/tcg_time

# 3. deck clusters + figure
python -m ml.clustering.cluster_decks --decks data/exports/decks_export.csv `
    --card-names data/exports/cards_export.csv --out ml/results/clusters

# 4. error analysis
python -m ml.evaluation.error_analysis --run ml/results/tcg_time `
    --clusters ml/results/clusters/assignments.csv --cards data/exports/cards_export.csv

# 5. model file for the API (use chosen_params from run_info.json)
python -m ml.training.train_item2vec --decks data/exports/decks_export.csv --out ml/models/item2vec.npz --dim 64
```

Each run folder holds `results_table.md` (paste into §6), `summary.csv`, `significance.csv`,
`per_deck.csv`, `per_hidden.csv`, `tuning.csv` and `run_info.json` (machine, run times,
Item2Vec back-end – for §5 Resources).

## Tests

```powershell
python -m pytest ml/tests -v
```

The tests use `preprocessing/synthetic.py`. Never report numbers from synthetic data.
