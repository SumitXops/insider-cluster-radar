import requests
import xml.etree.ElementTree as ET
import pandas as pd
import time

headers = {"User-Agent": "Sumit Kumar sumitsharma302005@gmail.com"}

companies = {
    "Ford": "0000037996",
    "Intel": "0000050863",
    "Pfizer": "0000078003",
    "Nike": "0000320187",
    "Boeing": "0000012927",
}

rows = []
for name, cik in companies.items():
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    data = requests.get(url, headers=headers).json()
    recent = data["filings"]["recent"]
    time.sleep(0.2)

    for i, form in enumerate(recent["form"][:40]):
        if form != "4":
            continue
        acc = recent["accessionNumber"][i].replace("-", "")
        doc = recent["primaryDocument"][i].split("/")[-1]
        xml_url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc}/{doc}"
        xml = requests.get(xml_url, headers=headers).text
        time.sleep(0.2)
        root = ET.fromstring(xml)
        who = root.findtext(".//rptOwnerName")
        for t in root.findall(".//nonDerivativeTransaction"):
            if t.findtext(".//transactionCode") == "P":
                rows.append({
                    "company": name,
                    "insider": who,
                    "date": t.findtext(".//transactionDate/value"),
                    "shares": float(t.findtext(".//transactionShares/value")),
                })

df = pd.DataFrame(rows)
df["date"] = pd.to_datetime(df["date"])

for company, group in df.groupby("company"):
    group = group.sort_values("date")
    for start in group["date"]:
        window = group[(group["date"] >= start) & (group["date"] <= start + pd.Timedelta(days=14))]
        if window["insider"].nunique() >= 2:
            print("CLUSTER:", company, window["insider"].nunique(), "insiders, from", start.date())
            break