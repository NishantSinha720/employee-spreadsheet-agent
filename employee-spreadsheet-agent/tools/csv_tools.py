
from pathlib import Path
import csv

def generate_employee_csv(path="output/employees.csv"):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(["Employee ID","Name","Department","Email","Salary"])
        for i in range(1,21):
            w.writerow([f"EMP{i:03}","Employee "+str(i),["Sales","HR","IT","Finance"][i%4],f"emp{i}@example.com",60000+i*1000])
    return {"success":True,"file":str(p.resolve()),"rows":20}
