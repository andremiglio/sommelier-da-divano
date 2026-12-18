"""Laboratorio del portafoglio - scarica i dati storici mensili (gira su GitHub Actions).

Fonti gratuite:
- Nasdaq 100: ETF QQQ, prezzo aggiustato per i dividendi (Yahoo Finance), dal 1999
- Titoli di Stato: fondo Vanguard Intermediate-Term Treasury (VFITX), aggiustato (Yahoo)
- Oro: prezzo mensile in dollari (dataset pubblico datasets/gold-prices su GitHub)
- Cambio euro/dollaro e tassi a breve USA ed euro (FRED, Federal Reserve di St. Louis)
Salva laboratorio/dati.json con i valori di fine mese.
"""
import csv, io, json, pathlib, time, urllib.request
from datetime import datetime, timezone

UA = {"User-Agent": "Mozilla/5.0"}
QUI = pathlib.Path(__file__).parent

def get(url):
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode()
        except Exception as e:
            print("riprovo", url, e); time.sleep(5 * (t + 1))
    raise SystemExit("non riesco a scaricare " + url)

def yahoo(sim):
    d = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sim}?period1=0&period2=9999999999&interval=1mo&events=div%2Csplit"))
    r = d["chart"]["result"][0]
    out = {}
    for ts, v in zip(r["timestamp"], r["indicators"]["adjclose"][0]["adjclose"]):
        if v is not None:
            out[datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m")] = round(v, 6)
    return out

def fred(serie):
    righe = list(csv.reader(io.StringIO(get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={serie}"))))[1:]
    mesi = {}
    for data, val in righe:
        if val not in (".", ""):
            mesi[data[:7]] = float(val)  # resta l'ultimo valore del mese
    return mesi

oro = {r["Date"]: float(r["Price"]) for r in csv.DictReader(io.StringIO(get(
    "https://raw.githubusercontent.com/datasets/gold-prices/main/data/monthly.csv")))}

dati = {
    "aggiornato": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    "nasdaq_usd": yahoo("QQQ"),
    "treasury_usd": yahoo("VFITX"),
    "oro_usd": oro,
    "eurusd": fred("DEXUSEU"),
    "tasso_usd": fred("TB3MS"),
    "tasso_eur": fred("ECBDFR"),
}
for k, v in dati.items():
    if isinstance(v, dict):
        print(k, len(v), min(v), max(v))
(QUI / "dati.json").write_text(json.dumps(dati))
