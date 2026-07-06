# Automated Subjective Answer Evaluation System

A GitHub-ready software engineering project that evaluates subjective answers through a Flask REST API using optional BERT sentence embeddings, lexical and rubric features, and multiple machine-learning classifiers. The repository includes a reproducible 10,000-row synthetic benchmark, Docker packaging, automated tests, CI, and AWS EC2/S3 infrastructure.

> Use this system as instructor decision support. It should not be the sole basis for high-stakes grading.

## Key capabilities

- Flask REST API and browser-based demo UI
- Optional BERT semantic similarity through `sentence-transformers`
- Decision Tree, Random Forest, and XGBoost training pipeline
- Explainable signals: semantic similarity, lexical overlap, concept recall, keyword coverage, numeric consistency, and negation alignment
- Reproducible 10,000-row synthetic dataset generator
- Docker and Gunicorn production packaging
- Pytest test suite and GitHub Actions CI
- Private encrypted S3 model storage and EC2 deployment through Terraform
- Model card, architecture documentation, API examples, and security guidance

## Included benchmark

The included synthetic benchmark generated **10,000 labeled answer pairs** and selected the strongest model by validation macro-F1.

| Model | Validation accuracy | Validation macro-F1 |
|---|---:|---:|
| Decision Tree | 87.00% | 86.80% |
| Random Forest | 98.25% | 98.25% |
| XGBoost | 96.44% | 96.42% |

The selected Random Forest achieved **98.80% test accuracy** and **98.80% macro-F1** on a held-out synthetic test split. These numbers demonstrate pipeline reproducibility only; they do not establish real classroom performance. See [`reports/test_report.json`](reports/test_report.json) and [`docs/MODEL_CARD.md`](docs/MODEL_CARD.md).

The included benchmark report was generated without BERT so the pipeline can be reproduced in lightweight environments. Run `make train-bert` to create a model with BERT sentence-similarity features.

## Architecture

```mermaid
flowchart LR
    A[Client / Demo UI] --> B[Flask API]
    B --> C[Input validation]
    C --> D[Feature extraction]
    D --> E[BERT similarity]
    D --> F[Lexical + rubric features]
    E --> G[DT / RF / XGBoost]
    F --> G
    G --> H[Label + score + explanation]
    I[CSV dataset] --> J[Training pipeline]
    J --> K[Model artifact]
    J --> L[Evaluation report]
    K --> M[Amazon S3]
    M --> B
    B --> N[Docker on Amazon EC2]
```

More detail: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)

## Repository structure

```text
subjective-answer-evaluator/
├── app/
│   ├── api/                 # Flask routes
│   ├── core/                # Configuration and logging
│   ├── ml/                  # Features and model bundle
│   ├── services/            # Inference and model loading
│   ├── static/              # Demo UI assets
│   └── templates/           # Demo UI
├── data/                    # Generated datasets
├── models/                  # Trained model artifacts
├── reports/                 # Evaluation metrics
├── scripts/                 # Dataset, training, evaluation, and S3 scripts
├── tests/                   # API and unit tests
├── docs/                    # API, architecture, AWS, and model documentation
├── infra/terraform/         # EC2, S3, IAM, and networking
├── .github/workflows/       # CI pipeline
├── Dockerfile
├── docker-compose.yml
└── Makefile
```

## Quick start

### 1. Create an environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
```

### 2. Generate 10,000 answer pairs

```bash
python scripts/generate_dataset.py --rows 10000
```

### 3. Train and evaluate models

Lightweight training:

```bash
python scripts/train.py
```

Training with BERT semantic features:

```bash
python scripts/train.py --enable-bert
```

The BERT command downloads `sentence-transformers/bert-base-nli-mean-tokens` on first use.

### 4. Run the API and demo UI

```bash
python run.py
```

Open `http://localhost:8000`.

### 5. Test an endpoint

```bash
curl -X POST http://localhost:8000/api/v1/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Explain why caching improves application performance.",
    "reference_answer": "Caching stores frequently requested data in a faster layer, reducing repeated database queries and latency.",
    "student_answer": "Caching keeps common data close to the application so fewer database calls are required and responses are faster.",
    "max_score": 10,
    "rubric_keywords": ["caching", "database", "latency"]
  }'
```

Example response:

```json
{
  "label": "correct",
  "score": 9.6,
  "max_score": 10.0,
  "confidence": 0.96,
  "feedback": [
    "The response is substantially aligned with the reference answer."
  ],
  "explanation": {
    "semantic_similarity": 0.74,
    "lexical_overlap": 0.42,
    "reference_concept_recall": 0.58,
    "rubric_keyword_coverage": 0.67,
    "numeric_consistency": 1.0
  }
}
```

Exact outputs vary by trained model.

## Docker

```bash
docker compose build
docker compose up -d
curl http://localhost:8000/health
```

The container runs Gunicorn with a health check and mounts model/report directories from the host.

## Testing and CI

```bash
make test
make lint
```

GitHub Actions runs linting, tests, coverage, synthetic-data generation, and a training smoke test on every pull request.

## Dataset format

Use a CSV with these columns:

```text
question,reference_answer,student_answer,rubric_keywords,label
```

- `rubric_keywords`: pipe-separated phrases such as `caching|database|latency`
- `label`: `incorrect`, `partial`, or `correct`

Train on your own dataset:

```bash
python scripts/train.py --data data/your_answers.csv --enable-bert
```

Do not commit student-identifiable or regulated data.

## AWS EC2 and S3

Terraform provisions:

- Amazon Linux 2023 EC2
- Dockerized Flask/Gunicorn application
- Private encrypted and versioned S3 artifact bucket
- IAM instance profile with bucket-scoped permissions
- Security group with public HTTP and restricted SSH

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit repository_url, ssh_cidr, and ssh_key_name.
terraform init
terraform plan
terraform apply
```

Deployment guide: [`docs/AWS_DEPLOYMENT.md`](docs/AWS_DEPLOYMENT.md)

## Responsible AI considerations

- Do not assign final grades without human review.
- Validate performance on representative institution-specific data.
- Investigate performance across language backgrounds and answer styles.
- Protect student data through authentication, encryption, private storage, and restricted logs.
- Review low-confidence, disputed, or high-impact outcomes manually.

## Resume-ready description

Use metrics only after reproducing and understanding them:

> Developed an automated answer-evaluation platform using Python, Flask REST APIs, BERT-based semantic features, Decision Trees, Random Forest, and XGBoost; built a reproducible pipeline for 10,000+ answer pairs, Dockerized the service, and deployed model artifacts through AWS EC2 and S3.

For the included synthetic benchmark, a defensible metric-specific version is:

> Developed a Flask-based answer-evaluation platform with optional BERT features and Decision Tree, Random Forest, and XGBoost models, achieving 98.8% held-out accuracy on a reproducible 10,000-row synthetic benchmark.

Clearly describe the benchmark as synthetic during interviews.

## License

MIT License
