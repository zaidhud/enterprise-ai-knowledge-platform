# Enterprise AI Knowledge Platform

An enterprise-style AI knowledge platform that allows employees to securely
search internal documentation and receive source-grounded answers through a
Retrieval-Augmented Generation architecture.

## Project objective

Organisations often store important knowledge across PDFs, Word documents,
runbooks, architecture documentation and internal policies. Finding the correct
information can be slow and inconsistent.

This platform will allow authorised users to upload internal documents and ask
questions using natural language. Relevant document sections will be retrieved
from a vector database and supplied to a large language model as context.

## Planned capabilities

- Secure document ingestion
- PDF, Word, Markdown and text processing
- Document chunking and metadata extraction
- Embedding generation
- Semantic vector search
- Retrieval-Augmented Generation
- Source citations
- User authentication and authorisation
- Containerised services
- Kubernetes deployment
- Terraform-managed AWS infrastructure
- GitHub Actions CI/CD
- Monitoring, logging and health checks

## Technology stack

- Python
- FastAPI
- OpenAI
- Qdrant
- React and TypeScript
- Docker
- Kubernetes
- AWS
- Terraform
- GitHub Actions
- Prometheus and Grafana

## Repository structure

```text
applications/
├── api/
├── frontend/
└── ingestion/

terraform/
kubernetes/
docs/
diagrams/
scripts/
monitoring/
.github/workflows/