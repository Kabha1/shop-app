# Shop App

[![CI](https://github.com/Kabha1/shop-app/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Kabha1/shop-app/actions/workflows/ci.yml)
[![Deploy site](https://github.com/Kabha1/shop-app/actions/workflows/deploy.yml/badge.svg?branch=main)](https://github.com/Kabha1/shop-app/actions/workflows/deploy.yml)
[![terraform](https://github.com/Kabha1/shop-app/actions/workflows/terraform.yml/badge.svg?branch=main)](https://github.com/Kabha1/shop-app/actions/workflows/terraform.yml)

A small Python shop app (pricing, coupons, loyalty points and shipping) that I use to practice a
production-style CI/CD pipeline, built during my DevOps course.

## The pipeline

Every push and pull request to `main` runs three GitHub Actions workflows:

| Workflow | What it does |
|---|---|
| **CI** (`ci.yml`) | Runs the tests on Python 3.12, 3.13 and 3.14 with a **100% branch-coverage gate**, checks code style with Ruff, and scans for security issues with Bandit and pip-audit. Dependencies are installed from hash-pinned requirements. |
| **Deploy site** (`deploy.yml`) | Runs the tests again, then publishes the site to GitHub Pages. Can also be started by hand. |
| **terraform** (`terraform.yml`) | When anything under `infra/` changes: `terraform fmt -check`, `terraform init` and `terraform validate`. |

The `main` branch is protected, so code only gets in through a pull request with passing checks.

## Project structure

```
app.py, pricing.py, admin.py, config.py   the app
tests/                                     pytest tests (pricing, coupons, loyalty, shipping)
site/                                      the static site deployed to GitHub Pages
infra/                                     Terraform: an AWS network (VPC and subnets) built from a module
.github/workflows/                         CI, deploy and Terraform workflows
```

## Run it locally

```bash
pip install -r requirements.txt
pytest -v
ruff check .
```

## Tech

Python · pytest · Ruff · Bandit · pip-audit · GitHub Actions · GitHub Pages · Terraform · AWS

## Author

Mohammed Kabha

- GitHub: <https://github.com/Kabha1>
- LinkedIn: <https://www.linkedin.com/in/muhammad-kabha-7b0a19421>
