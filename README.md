# AI Copyright & Ownership Checker (AICOC)

An advanced, local-first educational prototype for reviewing copyright and ownership considerations around AI-generated and AI-assisted content.

## Features

- Streamlit dashboard
- Guided assessment form for text, image, music and video
- Transparent rule-based assessment engine
- Human contribution and third-party material review prompts
- Jurisdiction notes for India and the United States
- Local SQLite assessment history
- Downloadable PDF reports
- Basic automated tests

## Requirements

- Python 3.10 or newer
- Internet access only to install dependencies (the app itself runs locally)

## Setup on Windows

1. Extract the project ZIP.
2. Open the extracted folder in VS Code.
3. Open the VS Code terminal.
4. Create a virtual environment:

   ```bash
   py -m venv .venv
   ```

5. Activate it:

   ```bash
   .venv\Scripts\activate
   ```

6. Install packages:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

7. Run the application:

   ```bash
   streamlit run app.py
   ```

Streamlit will show a local address, usually http://localhost:8501.

## Run tests

```bash
pytest -q
```

## Data storage

Assessment history is stored locally in `copyright_checker.db`, created automatically on first run. Do not upload confidential or sensitive documents to this educational prototype.

## Important limitation

The application is not a legal decision engine. It does not determine copyright ownership, authorship, infringement, originality or permission. It relies on user-entered information and provides educational issue-spotting only. Its attention levels are not legal conclusions or infringement probabilities.

## Legal references

- India Code, Copyright Act, 1957: https://www.indiacode.nic.in/indiacode/handle/123456789/1367
- Copyright Office, Government of India: https://copyright.gov.in/Copyright_Act_1957/chapter_i.html
- U.S. Copyright Office, AI Report Part 2 (2025): https://www.copyright.gov/newsnet/2025/1060.html
- Creative Commons Attribution 4.0: https://creativecommons.org/licenses/by/4.0/
