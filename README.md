# LMS Frontend Starter (Databricks Free Edition)

This is a Streamlit frontend starter that connects to Databricks SQL. It does not use Databricks Apps.

## Architecture

Browser -> Streamlit Community Cloud (or local Streamlit) -> Databricks SQL Warehouse -> Unity Catalog tables.

The original Databricks notebooks remain the backend. This starter does not assume notebook function names or database table schemas.

## 1. Create the connection details

In Databricks:
1. Open SQL Warehouses.
2. Start your available SQL warehouse.
3. Open Connection details and copy Server hostname and HTTP path.
4. Confirm the catalog, schema, and actual table names used by your LMS.
5. Create an appropriate credential if your Free Edition workspace supports it. Keep it private.

Databricks SQL Connector supports token authentication and OAuth flows; authentication availability depends on workspace configuration. See:
https://docs.databricks.com/en/dev-tools/python-sql-connector.html

## 2. Configure locally

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and replace every placeholder with real values. Do not commit the real secrets file.

## 3. Run

```bash
streamlit run app.py
```

Open the local URL printed in the terminal (usually http://localhost:8501).

## 4. Connect your real backend

The current template reads configured tables using `lms_backend/db.py`.
Update the `[tables]` mappings to match your real Unity Catalog tables.

For actions that write data (enrolment, quiz submission, profile updates), add calls to your actual backend functions or secured API. Do not guess table schemas or write operations.

For your AI agent, replace the TODO in the AI Learning Assistant page with the actual agent invocation or serving endpoint. The uploaded notebook HTML export did not contain the notebook source code needed to implement this safely.

## 5. Deploy outside Databricks

1. Push this folder to a GitHub repository.
2. Sign in to https://share.streamlit.io with GitHub.
3. Choose Create app, select the repository, branch, and `app.py`.
4. In the app settings, add the same values under Secrets. Do not put tokens in source code.
5. Deploy and test the app.

Streamlit Community Cloud deploys from GitHub and supports app secrets:
https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app

## Important security and Free Edition notes

- Never expose a Databricks token in frontend JavaScript or a public repository.
- A public Streamlit site must not use a shared administrator credential for unrestricted student access.
- Add authentication and per-user authorization before real student data is exposed.
- Check whether your Free Edition workspace allows the credential/authentication method you plan to use.
- Free Edition has quotas and limited serverless resources. Avoid expensive repeated queries; this starter caches table reads for 60 seconds.
- The starter is an integration scaffold, not a verified connection to your existing LMS until table names and backend calls are configured.
