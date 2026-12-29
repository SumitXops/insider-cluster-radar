import requests
import xml.etree.ElementTree as ET
import time

headers = {"User-Agent": "Sumit Kumar sumitsharma302005@gmail.com"}

companies = {
    "Ford": "0000037996",
    "Intel": "0000050863",
    "Pfizer": "0000078003",
    "Nike": "0000320187",
    "Boeing": "0000012927",
}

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
            code = t.findtext(".//transactionCode")
            shares = t.findtext(".//transactionShares/value")
            date = t.findtext(".//transactionDate/value")
            if code == "P":
                print(name, who, date, shares)
                