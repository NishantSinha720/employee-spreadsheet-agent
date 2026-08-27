import json
import re
from pathlib import Path

import ollama

from tools.csv_tools import generate_employee_csv
from tools.excel_tools import (
    import_csv_to_excel,
    verify_excel_workbook,
)
from tools.google_sheets_tools import (
    import_csv_to_google_sheet,
)


MODEL = "llama3.1:8b"

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "output" / "employees.csv"
EXCEL_PATH = BASE_DIR / "output" / "employees.xlsx"


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "generate_employee_csv",
            "description": (
                "Generate 20 realistic employee records "
                "and save them to output/employees.csv."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "import_csv_to_excel",
            "description": (
                "Open Microsoft Excel, import the generated "
                "employee CSV, and save it as output/employees.xlsx."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "verify_excel_workbook",
            "description": (
                "Verify that output/employees.xlsx exists "
                "and contains exactly 20 employee data rows."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "import_csv_to_google_sheet",
            "description": (
                "Create a Google Sheet and import the same "
                "employee CSV into it, then verify the data."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
]


def execute_tool(name, arguments=None):
    if arguments is None:
        arguments = {}

    if name == "generate_employee_csv":
        return generate_employee_csv(
            str(CSV_PATH)
        )

    if name == "import_csv_to_excel":
        return import_csv_to_excel(
            str(CSV_PATH),
            str(EXCEL_PATH)
        )

    if name == "verify_excel_workbook":
        return verify_excel_workbook(
            str(EXCEL_PATH),
            20
        )

    if name == "import_csv_to_google_sheet":
        return import_csv_to_google_sheet(
            str(CSV_PATH),
            "Nishant Employee Data"
        )

    return {
        "success": False,
        "step": name,
        "message": f"Unknown tool: {name}",
    }


def extract_text_tool_call(text):
    if not text:
        return None

    patterns = [
        r'"name"\s*:\s*"([^"]+)"\s*,\s*"parameters"\s*:\s*\{',
        r'"name"\s*:\s*"([^"]+)"\s*,\s*"arguments"\s*:\s*\{',
        r'"name"\s*:\s*"([^"]+)"',
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            re.IGNORECASE,
        )

        if match:
            return match.group(1)

    return None


def print_result(result):
    print(
        json.dumps(
            result,
            indent=2,
        )
    )


def main():
    print("=" * 60)
    print("NISHANT'S SPREADSHEET AI AGENT")
    print("=" * 60)
    print()

    user_prompt = input(
        "Prompt: What would you like me to do?\n> "
    ).strip()

    if not user_prompt:
        print("No prompt provided.")
        return

    messages = [
        {
            "role": "system",
            "content": """
You are an autonomous AI spreadsheet agent.

You must use the provided tools to complete the
user's request.

Available tools:

- generate_employee_csv
- import_csv_to_excel
- verify_excel_workbook
- import_csv_to_google_sheet

IMPORTANT:

You MUST actually call tools.

Do NOT print fake tool calls.

Do NOT write things such as:
{"name":"import_csv_to_excel","parameters":{}}

Instead, invoke the actual tool.

The application controls all file paths.

Never invent file paths.

For a request involving employee CSV, Excel,
and Google Sheets, determine the required tools
and execute them.

The normal dependency order is:

CSV generation
then Excel import
then Excel verification
then Google Sheets import.

Only report success after receiving success=True
from the actual tool.

If a tool fails, report the real error.

After the requested work is completed, provide
a concise summary.
""",
        },
        {
            "role": "user",
            "content": user_prompt,
        },
    ]

    executed = set()
    max_iterations = 12

    for iteration in range(max_iterations):
        try:
            response = ollama.chat(
                model=MODEL,
                messages=messages,
                tools=TOOLS,
            )

        except Exception as error:
            print()
            print("=" * 60)
            print("OLLAMA ERROR")
            print("=" * 60)
            print(error)
            return

        assistant_message = response["message"]

        messages.append(
            assistant_message
        )

        tool_calls = assistant_message.get(
            "tool_calls",
            [],
        )

        if tool_calls:
            for tool_call in tool_calls:
                function = tool_call["function"]

                tool_name = function["name"]

                arguments = function.get(
                    "arguments",
                    {},
                )

                if tool_name in executed:
                    continue

                print()
                print("=" * 60)
                print(
                    f"[AGENT] Executing: {tool_name}"
                )
                print("=" * 60)

                try:
                    result = execute_tool(
                        tool_name,
                        arguments,
                    )

                except Exception as error:
                    result = {
                        "success": False,
                        "step": tool_name,
                        "message": str(error),
                    }

                executed.add(tool_name)

                print_result(result)

                messages.append(
                    {
                        "role": "tool",
                        "content": json.dumps(
                            result
                        ),
                    }
                )

            continue

        content = assistant_message.get(
            "content",
            "",
        )

        fake_tool = extract_text_tool_call(
            content
        )

        if fake_tool and fake_tool not in executed:
            print()
            print("=" * 60)
            print(
                f"[RECOVERY] Detected requested tool: {fake_tool}"
            )
            print("=" * 60)

            try:
                result = execute_tool(
                    fake_tool,
                    {},
                )

            except Exception as error:
                result = {
                    "success": False,
                    "step": fake_tool,
                    "message": str(error),
                }

            executed.add(fake_tool)

            print_result(result)

            messages.append(
                {
                    "role": "user",
                    "content": (
                        f"The tool {fake_tool} has now been "
                        "executed by the application. "
                        "Continue with the remaining "
                        "required tools. Do not describe "
                        "a tool call as text."
                    ),
                }
            )

            continue

        required_tools = [
            "generate_employee_csv",
            "import_csv_to_excel",
            "verify_excel_workbook",
            "import_csv_to_google_sheet",
        ]

        request_lower = user_prompt.lower()

        needs_csv = (
            "csv" in request_lower
            or "employee" in request_lower
        )

        needs_excel = (
            "excel" in request_lower
            or "spreadsheet" in request_lower
        )

        needs_google = (
            "google" in request_lower
            or "sheets" in request_lower
        )

        if needs_csv and (
            "generate_employee_csv"
            not in executed
        ):
            print()
            print("=" * 60)
            print(
                "[RECOVERY] Executing CSV generation"
            )
            print("=" * 60)

            result = execute_tool(
                "generate_employee_csv",
                {},
            )

            executed.add(
                "generate_employee_csv"
            )

            print_result(result)

            messages.append(
                {
                    "role": "user",
                    "content": (
                        "CSV generation is complete. "
                        "Continue using tools."
                    ),
                }
            )

            continue

        if needs_excel and (
            "import_csv_to_excel"
            not in executed
        ):
            print()
            print("=" * 60)
            print(
                "[RECOVERY] Executing Excel import"
            )
            print("=" * 60)

            result = execute_tool(
                "import_csv_to_excel",
                {},
            )

            executed.add(
                "import_csv_to_excel"
            )

            print_result(result)

            messages.append(
                {
                    "role": "user",
                    "content": (
                        "Excel import is complete. "
                        "Continue using tools."
                    ),
                }
            )

            continue

        if needs_excel and (
            "verify_excel_workbook"
            not in executed
        ):
            print()
            print("=" * 60)
            print(
                "[RECOVERY] Verifying Excel workbook"
            )
            print("=" * 60)

            result = execute_tool(
                "verify_excel_workbook",
                {},
            )

            executed.add(
                "verify_excel_workbook"
            )

            print_result(result)

            messages.append(
                {
                    "role": "user",
                    "content": (
                        "Excel verification is complete. "
                        "Continue using tools."
                    ),
                }
            )

            continue

        if needs_google and (
            "import_csv_to_google_sheet"
            not in executed
        ):
            print()
            print("=" * 60)
            print(
                "[RECOVERY] Executing Google Sheets import"
            )
            print("=" * 60)

            result = execute_tool(
                "import_csv_to_google_sheet",
                {},
            )

            executed.add(
                "import_csv_to_google_sheet"
            )

            print_result(result)

            messages.append(
                {
                    "role": "user",
                    "content": (
                        "Google Sheets import is complete. "
                        "Continue with the final response."
                    ),
                }
            )

            continue

        print()
        print("=" * 60)
        print("AGENT")
        print("=" * 60)
        print(content)

        break

    print()
    print("=" * 60)
    print("FINAL STATUS")
    print("=" * 60)

    print(
        f"CSV: {CSV_PATH}"
    )

    print(
        f"Excel: {EXCEL_PATH}"
    )

    print(
        "Tools executed:"
    )

    for tool in executed:
        print(
            f"  [OK] {tool}"
        )

    print("=" * 60)


if __name__ == "__main__":
    main()