import requests

headers = {"User-Agent": "Sumit Kumar sumitsharma302005@gmail.com"}
url = "https://data.sec.gov/submissions/CIK0000320193.json"

response = requests.get(url, headers=headers)
data = response.json()

print(data["name"])
print(data["filings"]["recent"]["form"][:5])