import os
from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
creds = Credentials.from_service_account_file(
    os.getenv("GOOGLE_APPLICATION_CREDENTIALS"),
    scopes=SCOPES
)

service = build("sheets", "v4", credentials=creds)
SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")

def get_leads():
    sheet = service.spreadsheets()
    result = sheet.values().get(
        spreadsheetId=SPREADSHEET_ID,
        range="Leads!A2:E"
    ).execute()

    rows = result.get("values", [])
    leads = []

    for r in rows:
        leads.append({
            "id": r[0],
            "name": r[1],
            "email": r[2],
            "status": r[3],
            "source": r[4] if len(r) > 4 else ""
        })

    return leads

def update_lead_status(lead_id, status):
    sheet = service.spreadsheets()
    data = sheet.values().get(
        spreadsheetId=SPREADSHEET_ID,
        range="Leads!A2:E"
    ).execute().get("values", [])

    for i, row in enumerate(data):
        if row[0] == lead_id:
            sheet.values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=f"Leads!D{i+2}",
                valueInputOption="RAW",
                body={"values": [[status]]}
            ).execute()

def get_row_by_id(lead_id):
    """Return the lead row as a dict by lead_id"""
    leads = get_leads()
    for lead in leads:
        if lead["id"] == lead_id:
            return lead
    return None

def update_cell_by_id(lead_id, updates: dict):
    """Update columns for a lead by id"""
    for key, value in updates.items():
        if key == "status":
            update_lead_status(lead_id, value)
        # You can add more fields here if needed, e.g., "name", "email", etc.
