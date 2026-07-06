# Security Policy

Report security issues privately to the repository owner rather than opening a public issue.

## Data handling

- Do not submit personally identifiable or regulated student data to a public deployment.
- Use private S3 buckets, encryption, IAM roles, and least-privilege permissions.
- Avoid placing raw answers in logs.
- Add authentication and HTTPS before exposing the API publicly.
- Treat model artifacts and datasets as controlled application assets.
