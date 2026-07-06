# AWS EC2 and S3 Deployment

## Prerequisites

- AWS CLI authenticated locally
- Terraform 1.6+
- An existing EC2 key pair if SSH access is required
- A public GitHub repository URL

## Deploy

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit repository_url, ssh_key_name, and ssh_cidr.
terraform init
terraform fmt -check
terraform validate
terraform plan
terraform apply
```

Terraform provisions:

- Amazon Linux 2023 EC2 instance
- Dockerized Flask/Gunicorn application
- Private, encrypted, versioned S3 artifact bucket
- EC2 IAM role with access limited to the artifact bucket
- Security group exposing HTTP and restricting SSH to the configured CIDR

## Upload a trained model manually

```bash
python scripts/upload_artifacts.py \
  --bucket YOUR_BUCKET \
  models/best_model.joblib \
  models/model_metadata.json \
  reports/test_report.json
```

## Production hardening

Before public production use, add HTTPS through an Application Load Balancer or CloudFront, configure a domain and ACM certificate, restrict allowed origins, add authentication, move logs and metrics to CloudWatch, scan the image, and validate the model on representative data.
