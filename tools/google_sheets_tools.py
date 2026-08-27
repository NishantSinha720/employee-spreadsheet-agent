import csv
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
]

BASE_DIR = Path(__file__).resolve().parent.parent
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"


def import_csv_to_google_sheet(
    csv_path,
    title="Nishant Employee Data"
):
    csv_file = Path(csv_path).resolve()

    if not csv_file.exists():
        return {
            "success": False,
            "step": "google_sheets",
            "message": f"CSV file not found: {csv_file}",
        }

    if not CREDENTIALS_FILE.exists():
        return {
            "success": False,
            "step": "google_sheets",
            "message": (
                f"Google credentials not found: "
                f"{CREDENTIALS_FILE}"
            ),
        }

    try:
        credentials = None

        if TOKEN_FILE.exists():
            try:
                credentials = Credentials.from_authorized_user_file(
                    str(TOKEN_FILE),
                    SCOPES,
                )
            except Exception:
                credentials = None

        if not credentials or not credentials.valid:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE),
                SCOPES,
            )

            credentials = flow.run_local_server(
                host="localhost",
                port=0,
                access_type="offline",
                prompt="consent",
            )

            TOKEN_FILE.write_text(
                credentials.to_json(),
                encoding="utf-8",
            )

        service = build(
            "sheets",
            "v4",
            credentials=credentials,
        )

        with csv_file.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            rows = list(csv.reader(file))

        spreadsheet = (
            service.spreadsheets()
            .create(
                body={
                    "properties": {
                        "title": title
                    }
                }
            )
            .execute()
        )

        spreadsheet_id = spreadsheet["spreadsheetId"]

        service.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range="Sheet1!A1",
            valueInputOption="RAW",
            body={
                "values": rows
            },
        ).execute()

        verification = (
            service.spreadsheets()
            .values()
            .get(
                spreadsheetId=spreadsheet_id,
                range="Sheet1",
            )
            .execute()
        )

        imported_rows = len(
            verification.get("values", [])
        )

        expected_rows = len(rows)

        return {
            "success": imported_rows == expected_rows,
            "step": "google_sheets",
            "spreadsheet_id": spreadsheet_id,
            "sheet_url": (
                "https://docs.google.com/spreadsheets/d/"
                f"{spreadsheet_id}"
            ),
            "rows_imported": imported_rows,
            "expected_rows": expected_rows,
            "message": (
                "Google Sheets import and verification successful."
                if imported_rows == expected_rows
                else "Google Sheets verification failed."
            ),
        }

    except Exception as error:
        return {
            "success": False,
            "step": "google_sheets",
            "message": str(error),
        }
