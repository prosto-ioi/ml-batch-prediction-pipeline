# Practical Task 7 — Batch Prediction Pipeline

A small but complete batch ML system that simulates how predictions are produced in production:

```
 ┌──────────────┐   read new rows   ┌──────────────────┐  predict  ┌──────────────┐
 │  input_data  │ ────────────────▶ │ batch_predict.py │ ────────▶ │ predictions  │
 │  (SQLite)    │                   │  + model.joblib  │   write   │  (SQLite)    │
 └──────────────┘                   └──────────────────┘           └──────────────┘
        ▲                                    ▲
        │ new data arrives                   │ every 5 min
 generate_new_data.py              scheduler.py  /  cron  /  Windows Task Scheduler
```

**Dataset:** Iris (4 numeric features, 3 classes) — bundled with scikit-learn, no download needed.
**Model:** `StandardScaler + RandomForestClassifier` (test accuracy ≈ 0.90).
**Database:** SQLite (`data/pipeline.db`) — a single file, no server to install.

## Project structure

```
batch-prediction-pipeline/
├── src/
│   ├── config.py             # paths, schedule interval, feature list
│   ├── db.py                 # DB connection + table schema
│   ├── init_db.py            # create tables, load input data
│   ├── train_model.py        # train & save the model
│   ├── batch_predict.py      # THE BATCH JOB (read -> predict -> write)
│   ├── scheduler.py          # Python scheduler (every N minutes)
│   ├── generate_new_data.py  # simulates new incoming rows
│   └── show_results.py       # prints latest predictions
├── scheduling/
│   ├── crontab.example       # cron line for Linux / macOS
│   ├── run_batch.sh          # wrapper called by cron
│   ├── run_batch.bat         # wrapper called by Windows Task Scheduler
│   └── setup_windows_task.bat# registers the Windows task (every 5 min)
├── tests/test_pipeline.py    # end-to-end test
├── data/  models/  logs/     # created at runtime (git-ignored)
└── requirements.txt
```

## Database schema

**input_data**

| column | type | note |
|---|---|---|
| id | INTEGER PK | autoincrement |
| sepal_length | REAL | feature |
| sepal_width | REAL | feature |
| petal_length | REAL | feature |
| petal_width | REAL | feature |
| created_at | TEXT | when the row arrived |

**predictions**

| column | type | note |
|---|---|---|
| id | INTEGER PK | = `input_data.id` (foreign key) |
| prediction | TEXT | predicted class (`setosa` / `versicolor` / `virginica`) |
| prediction_timestamp | TEXT | UTC time of the batch run |

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate      Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python -m src.init_db          # 1. create DB + 150 input rows
python -m src.train_model      # 2. train and save models/model.joblib
python -m src.batch_predict    # 3. run one batch -> predictions table
python -m src.show_results     # 4. look at the results
```

## How the batch job works (`src/batch_predict.py`)

1. connects to the database
2. reads only rows from `input_data` that **do not yet have a prediction** (`LEFT JOIN ... WHERE p.id IS NULL`)
3. loads the trained model from `models/model.joblib`
4. generates predictions
5. writes them into `predictions` with a timestamp

Because only new rows are scored, the job is **idempotent**: running it every 5 minutes never duplicates work. `--all` re-scores everything (`INSERT OR REPLACE`). Every run is logged to `logs/batch_predict.log`.

## Scheduling

### Option A — Python scheduler (any OS)

```bash
python -m src.scheduler                 # every 5 minutes, Ctrl+C to stop
python -m src.scheduler --interval 10   # every 10 minutes
python -m src.scheduler --simulate 5    # also insert 5 new rows before each run (demo)
python -m src.scheduler --interval 0.1 --simulate 5 --max-runs 3   # 20-second demo
```

The scheduler uses only the standard library, keeps a fixed cadence (no drift), and one failed run does not stop it.

### Option B — cron (Linux / macOS)

```bash
crontab -e
# add (with your real path):
*/5 * * * * /bin/bash /ABSOLUTE/PATH/batch-prediction-pipeline/scheduling/run_batch.sh
```

Output goes to `logs/cron.log`.

### Option C — Windows Task Scheduler (cron analogue on Windows)

```bat
scheduling\setup_windows_task.bat               :: creates task, every 5 minutes
schtasks /Run /TN "BatchPredictionPipeline"     :: run now to test
schtasks /Delete /TN "BatchPredictionPipeline" /F
```

## Example output

```
input_data rows: 165 | predictions rows: 165 | pending: 0

 id  sepal_length  sepal_width  petal_length  petal_width prediction      prediction_timestamp
165          6.50         3.09          4.75         1.53 versicolor 2026-12-04T10:40:08+00:00
164          7.10         2.99          5.33         2.16  virginica 2026-12-04T10:40:08+00:00
162          4.59         3.35          1.27         0.20     setosa 2026-12-04T10:40:08+00:00
```

Scheduler log:

```
[INFO] === Scheduled run #1 ===
[INFO] Simulated 5 new input rows
[INFO] Read 5 new rows from input_data
[INFO] Wrote 5 predictions. Distribution: {'versicolor': 2, 'setosa': 2, 'virginica': 1}
[INFO] Next run at 15:40:05
```

## Tests

```bash
python -m unittest discover tests
```

The test builds a temporary DB, trains the model, checks that the first run scores 150 rows, a second run scores 0, and after 7 new rows arrive exactly 7 are scored.

---

### Кратко по-русски

1. `pip install -r requirements.txt`
2. `python -m src.init_db` — создаёт БД и таблицы `input_data`, `predictions`
3. `python -m src.train_model` — обучает модель
4. `python -m src.batch_predict` — один прогон пакетного предсказания
5. `python -m src.scheduler --simulate 5` — автоматический запуск каждые 5 минут (с имитацией новых данных)

На Windows вместо cron можно использовать `scheduling\setup_windows_task.bat` (Планировщик заданий).
