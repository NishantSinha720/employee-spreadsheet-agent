from pathlib import Path

import win32com.client


def import_csv_to_excel(csv_path, output_path="output/employees.xlsx"):
    csv_file = Path(csv_path).resolve()
    xlsx_file = Path(output_path).resolve()

    if not csv_file.exists():
        return {
            "success": False,
            "message": f"CSV file not found: {csv_file}"
        }

    xlsx_file.parent.mkdir(parents=True, exist_ok=True)

    excel = None
    workbook = None

    try:
        print("[EXCEL] Starting Microsoft Excel...")

        excel = win32com.client.Dispatch("Excel.Application")
        excel.Visible = True

        print("[EXCEL] Opening CSV...")

        workbook = excel.Workbooks.Open(str(csv_file))

        print("[EXCEL] Saving Excel workbook...")

        workbook.SaveAs(
            str(xlsx_file),
            FileFormat=51
        )

        workbook.Close(SaveChanges=True)
        workbook = None

        print("[EXCEL] Workbook saved.")

        return {
            "success": True,
            "csv_path": str(csv_file),
            "excel_path": str(xlsx_file),
            "message": "CSV imported into Excel successfully."
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }

    finally:
        if workbook is not None:
            try:
                workbook.Close(SaveChanges=False)
            except Exception:
                pass

        if excel is not None:
            try:
                excel.Quit()
            except Exception:
                pass


def verify_excel_workbook(workbook_path, expected_rows=20):
    workbook_file = Path(workbook_path).resolve()

    if not workbook_file.exists():
        return {
            "success": False,
            "message": f"Excel workbook not found: {workbook_file}"
        }

    excel = None
    workbook = None

    try:
        print("[EXCEL] Verifying workbook...")

        excel = win32com.client.Dispatch("Excel.Application")
        excel.Visible = False

        workbook = excel.Workbooks.Open(
            str(workbook_file),
            ReadOnly=True
        )

        worksheet = workbook.Worksheets(1)

        used_rows = worksheet.UsedRange.Rows.Count

        data_rows = used_rows - 1

        workbook.Close(SaveChanges=False)
        workbook = None

        success = data_rows == expected_rows

        return {
            "success": success,
            "rows_found": data_rows,
            "expected_rows": expected_rows,
            "workbook_path": str(workbook_file),
            "message": (
                "Excel verification successful."
                if success
                else "Excel verification failed."
            )
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }

    finally:
        if workbook is not None:
            try:
                workbook.Close(SaveChanges=False)
            except Exception:
                pass

        if excel is not None:
            try:
                excel.Quit()
            except Exception:
                pass
