# Employee Spreadsheet AI Agent

Autonomous local AI agent using Ollama tool calling to generate employee CSV data, import it into Microsoft Excel, verify the workbook, and import/verify the same data in Google Sheets.

## Requirements
- Windows
- Python 3.12
- Microsoft Excel
- Ollama with `llama3.1:8b`
- Google Cloud project with Google Sheets API and Google Drive API enabled
- Google OAuth Desktop credentials

## Setup
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
ollama pull llama3.1:8b
```

Place the downloaded Google OAuth Desktop JSON in the project root as `credentials.json`. Never commit or share it. On first Google Sheets use, browser authorization creates `token.json`; it is also private.

## Run
```powershell
python .\agent.py
```
Use: `Create an employee CSV and import it into Excel and Google Sheets.`

## Expected result
The agent dynamically selects reusable tools for CSV generation, Excel import, Excel verification, and Google Sheets import. The CSV contains 20 employee rows; Google Sheets reports 21 rows including the header. The Excel workbook is saved as `output/employees.xlsx`.

## Test
```powershell
python -m tests.test_csv
```

## Demo video
Show project structure, Ollama model, one natural-language prompt, tool execution, Excel workbook, Excel verification, Google Sheet, Google verification, and final status.

## Security
`credentials.json`, `token.json`, `.venv`, caches, and generated outputs are excluded from the submission package.
