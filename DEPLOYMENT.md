# HargaIQ public portfolio deployment

This is a standalone release copy; the original Mac project is unchanged. Frozen official data through 25 December 2026, not a live service. No secrets, accounts, paid APIs, local virtual environment or installation logs included.

## Streamlit Community Cloud
1. Create a separate GitHub repository and upload/commit the contents of this folder, keeping the folder structure and attribution intact. Public repository visibility exposes all source and data files; choose explicitly.
2. Visit https://share.streamlit.io/ and connect GitHub if necessary. Select Create app, the repository and branch (usually main), entry file app.py. Choose Python 3.12 under Advanced settings. No secrets needed. Pick an available subdomain. Deploy.
3. Verify the deployed app opens without developer account access and test Market brief, Basket lab, Forecast studio and Data room on desktop and phone. Check CSV download, missing-data refusal and verified snapshot date.
4. Free Community Cloud may hibernate or throttle. Not an uptime guarantee; inspect logs on cold start or failures. DuckDB query budget is 384MB per connection and caches are bounded; these are safeguards, not a guaranteed total process RAM cap. If resource limits arise, profile and tune further.

## Local reproduction
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest tests -q
python -m streamlit run app.py --server.address 127.0.0.1

Official hosting documentation: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

Data attribution and methodological limitations: see README.md. This release retains exact snapshot files and SHA256 manifest, not any private records.
