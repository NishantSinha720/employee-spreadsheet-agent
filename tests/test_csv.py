from tools.csv_tools import generate_employee_csv


def test_csv():
    result = generate_employee_csv()

    print(result)

    assert result["success"] is True
    assert result["rows"] == 20


if __name__ == "__main__":
    test_csv()
