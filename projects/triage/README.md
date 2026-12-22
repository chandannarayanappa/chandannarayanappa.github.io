# Triage | Review support tickets in batches

Turn a CSV export into a queue that puts ambiguous tickets first. An analyst approves every assignment.

## Review an export

After installing the requirements below, run this in the project directory.

    python batch.py tickets.csv > review.csv

[Example tickets](tickets.csv) · [Expected queue](queue.csv)

Use a UTF-8 CSV with a unique id and a text column. Try the synthetic examples first. Use only approved, de-identified inputs. The queue omits ticket bodies and preserves input order within each group. Missing or long descriptions go to review. Duplicate IDs stop the batch. Use a separate output file.

Look up each ID in your help desk before assigning it. The score gap measures the difference between the top two scores. It is not a probability of correctness. Replace train.tsv with representative labeled examples and independently evaluate before relying on suggestions. The bundled model only covers four teams.

A local incident-routing API recommends identity, payments, storage or messaging. It returns the closest training examples and a reason for deferring uncertain tickets. It never assigns tickets or calls an external model.

## Run with Python 3.12

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python triage.py "card charged twice"
    python triage.py evaluate
    python triage.py challenge
    python -m unittest -v
    python triage.py serve

On Windows use .venv\Scripts\activate instead. From a second terminal:

    curl -H 'Content-Type: application/json' -d '{"text":"order a new desk"}' http://127.0.0.1:8200/triage

## Model and evaluation

At startup, fit word unigram and bigram TF-IDF and regularized logistic regression on 32 synthetic tickets. Compare the predicted class with the closest training example by cosine similarity. Defer if similarity is below 0.25, fewer than two token occurrences are known, vocabulary coverage is below 60%, the top two model scores differ by less than 0.15, or the nearest example disagrees. Scores are uncalibrated. Evidence explains lexical similarity, not causality.

| Synthetic set | Recommendations | Correct among recommended | Deferred |
| --- | ---: | ---: | ---: |
| Development before vocabulary check | 19/24 | 16/19 | 5 |
| Development after vocabulary check | 15/24 | 15/15 | 9 |
| Separate challenge after tuning | 8/12 | 6/8 | 4 |

The baseline routed a desk order to payments on the strength of “order”. The added check fixed that case and also deferred a genuine bank issue. The challenge set exposes payroll vocabulary and mixed incidents that still fool the model. Human review remains necessary. These hand-written sets are small and share language with training examples. Results do not estimate production performance.

The TSV files use team, tab, text. The review label means out of scope or ambiguous. The JSON reports include errors and a threshold sweep. To reproduce baseline.json, remove the limited vocabulary coverage branch in Router.predict and run evaluate. Use evaluate for development and preserve fresh independent data for future validation.

Use synthetic data for the API demo. Basic token cleanup is incomplete for sensitive data. The evidence includes training text. This local HTTP service has no authentication or rate limiting.