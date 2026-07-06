# Model Card

## Intended use

The system estimates whether a subjective answer is **incorrect**, **partial**, or **correct** relative to a reference answer and optional rubric keywords. It is designed for demonstrations, instructor decision support, and engineering experimentation.

## Not intended for

- Fully automated high-stakes grading
- Admissions, employment, disciplinary, or legal decisions
- Evaluation without instructor review
- Deployment on a new domain without local validation

## Model design

The training pipeline compares Decision Tree, Random Forest, and XGBoost classifiers over these features:

- BERT sentence similarity when enabled
- Pairwise TF-IDF-style cosine similarity
- Jaccard token overlap
- Reference concept recall
- Rubric keyword coverage
- Answer length ratio
- Numeric consistency
- Negation alignment

## Included benchmark

The repository includes a reproducible 10,000-row **synthetic** benchmark. The generated test report records the exact held-out metrics. Synthetic performance is not evidence of real classroom accuracy.

## Risks and limitations

- Reference-answer bias can penalize valid alternative reasoning.
- Language proficiency and writing style may affect scores.
- Keyword matching can reward superficial overlap.
- BERT similarity may miss domain-specific nuance.
- Confidence values require calibration on real institution-specific data.

## Human oversight

An instructor should review the answer, model explanation, rubric alignment, and any low-confidence or disputed result before assigning a grade.
