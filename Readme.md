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

1.  **Clone the repository**
    ```bash
    git clone [https://github.com/yourusername/autodev.git](https://github.com/yourusername/autodev.git)
    cd autodev
    ```

2.  **Configure environment**
    Create a `.env` file in the root directory with the following variables:
    ```ini
    APP_ENV=development
    REDIS_URL=redis://redis:6379/0
    OPENAI_API_KEY=sk-your-openai-key
    GITHUB_WEBHOOK_SECRET=your-secure-secret
    ```

3.  **Run the application**
    Start the services using Docker Compose:
    ```bash
    docker-compose up --build
    ```
    The API will run on `http://localhost:8000`.

4.  **Expose to GitHub**
    Use ngrok to expose your local port to the internet:
    ```bash
    ngrok http 8000
    ```
    Copy the generated HTTPS URL (e.g., `https://xyz.ngrok-free.app`).

5.  **Configure Webhook**
    In your target GitHub repository, go to **Settings > Webhooks > Add webhook**:
    * **Payload URL:** Paste your ngrok URL and append `/webhook` (e.g., `https://xyz.ngrok-free.app/webhook`).
    * **Content type:** Select `application/json`.
    * **Secret:** Enter the `GITHUB_WEBHOOK_SECRET` from your `.env` file.
    * **Events:** Select "Let me select individual events" and check **Workflow jobs**.

## Usage

Once running, the agent listens for failed GitHub Action runs.

1.  **Trigger:** A commit breaks the build in the target repository.
2.  **Detection:** AutoDev receives the failure webhook.
3.  **Remediation:** The agent clones the code, identifies the error, and applies a fix.
4.  **Resolution:** If the local verification passes, the agent pushes a new commit (e.g., `fix: AutoDev repaired app.py`).