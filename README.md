<div align="center">

# Insider Cluster Radar

[![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Code&pause=1000&color=4ADE80&center=true&vCenter=true&width=600&lines=Track+insider+buying+clusters;Powered+by+SEC+Form+4+filings;Built+with+Python+and+Streamlit)](https://github.com/SumitXops/insider-cluster-radar)

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-app-red)
![SEC EDGAR](https://img.shields.io/badge/Data-SEC%20EDGAR-green)


### 🔴 [Live demo](https://insider-cluster-radar.streamlit.app/)



<img src="assets/chart.svg" width="80%" />


</div>

## What it does
- Pulls recent Form 4 filings from the SEC EDGAR API
- Keeps open-market purchases only (transaction code P)
- Flags clusters where several insiders buy within a set window
- Scores each cluster from 0 to 100 by insider count and dollar value
- Shows charts, a one-year price line and a CSV download

## Screenshots
![Signals](assets/Signals.png)
![Charts](assets/Charts.png)
![Data](assets/Data.png)




## Run it
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Tech
Python, Streamlit, Requests, SEC EDGAR API

## Notes
Set your own name and email in the User-Agent header in app.py, as the SEC requires.