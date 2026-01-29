# AutoDev: Self-Healing CI/CD Agent

AutoDev is an autonomous agent that monitors GitHub Actions workflows. When a build fails, it clones the repository, analyzes the build logs, uses an LLM to generate a code fix, verifies the fix locally, and pushes the solution back to the branch.

## Architecture

* **Listener (FastAPI):** Receives `workflow_job` webhooks from GitHub.
* **Broker (Redis):** Queues failure events for asynchronous processing.
* **Worker (Celery):** Executes the remediation logic in a sandboxed environment.
* **Brain (OpenAI GPT-4):** Analyzes errors and writes code patches.

## Prerequisites

* Docker & Docker Compose
* OpenAI API Key
* GitHub Repository with Actions enabled

## Setup

**To be finished**