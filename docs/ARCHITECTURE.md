# Architecture

```mermaid
flowchart LR
    A[Web UI / API Client] --> B[Flask REST API]
    B --> C[Request Validation]
    C --> D[Feature Extractor]
    D --> E[BERT Semantic Similarity]
    D --> F[Lexical / Rubric / Numeric Features]
    E --> G[Classifier: RF / DT / XGBoost]
    F --> G
    G --> H[Score + Label + Explanation]
    I[Training CSV] --> J[Training Pipeline]
    J --> K[Evaluation Report]
    J --> L[Model Artifact]
    L --> M[Amazon S3]
    M --> B
    B --> N[Docker on Amazon EC2]
```

## Components

- **Flask API:** validates requests and returns structured predictions.
- **Feature extraction:** combines optional BERT sentence embeddings with TF-IDF-style similarity, token overlap, keyword coverage, length, numeric consistency, and negation alignment.
- **Model selection:** trains Decision Tree, Random Forest, and XGBoost classifiers and selects the highest validation macro-F1 model.
- **Artifact storage:** model and reports can be uploaded to a private encrypted S3 bucket.
- **Deployment:** Dockerized Gunicorn service runs on EC2; Terraform provisions EC2, IAM, S3, networking, and least-privilege artifact access.

## Reliability design

- Health and readiness endpoints
- Model fallback scorer when an artifact is unavailable
- Bounded request size and input validation
- Docker health checks and restart policy
- Private S3 bucket with encryption, versioning, and blocked public access
- EC2 IAM role instead of static AWS credentials
