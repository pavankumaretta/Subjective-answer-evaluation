# Publish to GitHub

```bash
unzip subjective-answer-evaluator.zip
cd subjective-answer-evaluator

git init
git add .
git commit -m "Build automated subjective answer evaluation system"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/subjective-answer-evaluator.git
git push -u origin main
```

Generated datasets and model binaries are ignored by default. The repository keeps a small sample dataset, model metadata, and the benchmark report. Recreate the full benchmark with:

```bash
make generate
make train
```

Before publishing, replace `YOUR_USERNAME` in Terraform examples and add screenshots or a short demo GIF after running the application.
