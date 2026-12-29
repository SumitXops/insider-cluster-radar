import requests
import xml.etree.ElementTree as ET

headers = {"User-Agent": "Sumit Kumar sumitsharma302005@gmail.com"}
cik = "0000320193"

url = f"https://data.sec.gov/submissions/CIK{cik}.json"
data = requests.get(url, headers=headers).json()
recent = data["filings"]["recent"]

for i, form in enumerate(recent["form"][:20]):
    if form == "4":
        acc = recent["accessionNumber"][i].replace("-", "")
        doc = recent["primaryDocument"][i].split("/")[-1]
        xml_url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc}/{doc}"
        xml = requests.get(xml_url, headers=headers).text
        root = ET.fromstring(xml)
        who = root.findtext(".//rptOwnerName")
        for t in root.findall(".//nonDerivativeTransaction"):
            code = t.findtext(".//transactionCode")
            shares = t.findtext(".//transactionShares/value")
            print(who, code, shares)
            