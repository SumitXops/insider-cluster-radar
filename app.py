import streamlit as st
import requests
import xml.etree.ElementTree as ET
import time
from datetime import datetime, timedelta

st.set_page_config(page_title="Insider Radar", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 2rem;}
.signal {
    padding: 14px 18px; border-radius: 10px; margin-bottom: 10px;
    background: #131a22; border-left: 5px solid #4ade80;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    animation: fadeUp 0.5s ease both;
}
.signal.med {border-left-color: #facc15;}
.signal:hover {
    transform: translateY(-3px);
    box-shadow: 0 6px 18px rgba(74, 222, 128, 0.15);
}
.signal.med:hover {box-shadow: 0 6px 18px rgba(250, 204, 21, 0.15);}
.signal .t {font-size: 1.05rem; font-weight: 600;}
.signal .s {color: #8b98a5; font-size: 0.85rem;}
@keyframes fadeUp {
    from {opacity: 0; transform: translateY(8px);}
    to {opacity: 1; transform: translateY(0);}
}
[data-testid="stMetric"] {transition: transform 0.2s ease;}
[data-testid="stMetric"]:hover {transform: scale(1.03);}
</style>
""", unsafe_allow_html=True)

headers = {"User-Agent": "Sumit Kumar sumitsharma302005@gmail.com"}

companies = {
    "Ford": ("F", "0000037996"),
    "Intel": ("INTC", "0000050863"),
    "Pfizer": ("PFE", "0000078003"),
    "Nike": ("NKE", "0000320187"),
    "Boeing": ("BA", "0000012927"),
}

def money(v):
    if v >= 1_000_000:
        return f"${v/1_000_000:.1f}M"
    if v >= 1_000:
        return f"${v/1_000:.0f}K"
    return f"${v:,.0f}"

st.sidebar.header("Controls")
window_days = st.sidebar.slider("Cluster window (days)", 7, 30, 14)
min_insiders = st.sidebar.slider("Minimum insiders", 2, 5, 2)
picked = st.sidebar.selectbox("Inspect company", list(companies.keys()))

@st.cache_data(ttl=3600)
def load_buys():
    buys = []
    for name, (ticker, cik) in companies.items():
        url = f"https://data.sec.gov/submissions/CIK{cik}.json"
        recent = requests.get(url, headers=headers).json()["filings"]["recent"]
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
                    date = datetime.strptime(t.findtext(".//transactionDate/value")[:10], "%Y-%m-%d")
                    shares = float(t.findtext(".//transactionShares/value"))
                    price = t.findtext(".//transactionPricePerShare/value")
                    price = float(price) if price else 0.0
                    buys.append({"Company": name, "Insider": who, "Date": date.date(),
                                 "Shares": shares, "Price": price, "Value": round(shares * price)})
    return buys

@st.cache_data(ttl=3600)
def load_prices(ticker):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=1y&interval=1d"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}).json()
    result = r["chart"]["result"][0]
    days = [datetime.fromtimestamp(t).date() for t in result["timestamp"]]
    closes = result["indicators"]["quote"][0]["close"]
    return {d: c for d, c in zip(days, closes) if c is not None}

st.title("Insider Radar")
st.caption("Tracking clusters of insider purchases from SEC Form 4 filings")

with st.spinner("Pulling SEC Form 4 filings..."):
    buys = load_buys()

clusters = []
for company in companies:
    items = sorted([b for b in buys if b["Company"] == company], key=lambda b: b["Date"])
    for b in items:
        end = b["Date"] + timedelta(days=window_days)
        group = [x for x in items if b["Date"] <= x["Date"] <= end]
        people = {x["Insider"] for x in group}
        if len(people) >= min_insiders:
            clusters.append({"Company": company, "Insiders": len(people), "Start": b["Date"],
                             "Value": sum(x["Value"] for x in group)})
            break

total_value = sum(b["Value"] for b in buys)
biggest = max(buys, key=lambda b: b["Value"]) if buys else None
m1, m2, m3, m4 = st.columns(4)
m1.metric("Purchases found", len(buys))
m2.metric("Active clusters", len(clusters))
m3.metric("Total value bought", money(total_value))
m4.metric("Largest buy", money(biggest["Value"]) if biggest else "n/a",
          biggest["Company"] if biggest else None,
          delta_color="off", delta_arrow="off")

tab1, tab2, tab3 = st.tabs(["Signals", "Charts", "Data"])

with tab1:
    if not clusters:
        st.info("No clusters with these settings.")
    for c in sorted(clusters, key=lambda c: -c["Insiders"]):
        score = min(100, c["Insiders"] * 25 + int(c["Value"] / 100000))
        css = "signal" if c["Insiders"] >= 3 else "signal med"
        label = "STRONG" if c["Insiders"] >= 3 else "MODERATE"
        st.markdown(
            f"<div class='{css}'><div class='t'>{c['Company']} · {label} · score {score}</div>"
            f"<div class='s'>{c['Insiders']} insiders bought from {c['Start']} "
            f"· {money(c['Value'])} total</div></div>", unsafe_allow_html=True)

with tab2:
    left, right = st.columns(2)
    with left:
        st.subheader("Insider buying by company ($)")
        by_company = {}
        for b in buys:
            by_company[b["Company"]] = by_company.get(b["Company"], 0) + b["Value"]
        st.bar_chart(by_company)
    with right:
        st.subheader(f"{picked}: one-year price")
        try:
            st.line_chart(load_prices(companies[picked][0]))
        except Exception:
            st.warning("Could not load price data right now.")

with tab3:
    show_all = st.toggle("Show all companies", value=True)
    rows = [b for b in buys if show_all or b["Company"] == picked]
    st.dataframe(rows, width="stretch")
    csv = "Company,Insider,Date,Shares,Price,Value\n" + "\n".join(
        f"{b['Company']},{b['Insider']},{b['Date']},{b['Shares']},{b['Price']},{b['Value']}" for b in rows)
    st.download_button("Download CSV", csv, file_name="insider_buys.csv")