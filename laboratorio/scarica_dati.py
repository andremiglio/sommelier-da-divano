"""Laboratorio del portafoglio - scarica i dati storici mensili (gira su GitHub Actions).

Fonti gratuite:
- Nasdaq 100: ETF QQQ, prezzo aggiustato per i dividendi (Yahoo Finance), dal 1999
- Titoli di Stato: fondo Vanguard Intermediate-Term Treasury (VFITX), aggiustato (Yahoo)
- Oro: prezzo mensile in dollari (dataset pubblico datasets/gold-prices su GitHub)
- Cambio euro/dollaro ed Euribor (Banca centrale europea), tasso T-bill USA (Yahoo)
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
            out[datetime.fromtimestamp(ts + 3 * 86400, timezone.utc).strftime("%Y-%m")] = round(v, 6)
    return out

def bce(chiave):
    testo = get(f"https://data-api.ecb.europa.eu/service/data/{chiave}?format=csvdata")
    return {r["TIME_PERIOD"][:7]: float(r["OBS_VALUE"]) for r in csv.DictReader(io.StringIO(testo)) if r.get("OBS_VALUE")}

def yahoo_tasso(sim):
    d = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sim}?period1=0&period2=9999999999&interval=1mo"))
    r = d["chart"]["result"][0]
    return {datetime.fromtimestamp(ts + 3 * 86400, timezone.utc).strftime("%Y-%m"): v
            for ts, v in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if v is not None}

oro = {r["Date"]: float(r["Price"]) for r in csv.DictReader(io.StringIO(get(
    "https://raw.githubusercontent.com/datasets/gold-prices/main/data/monthly.csv")))}

dati = {
    "aggiornato": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    "nasdaq_usd": yahoo("QQQ"),
    "treasury_usd": yahoo("VFITX"),
    "europa_usd": yahoo("IEV"),        # iShares Europe ETF (S&P Europe 350), dal 2000
    "bund_eur": yahoo("XGLE.DE"),      # Xtrackers Eurozone Government Bond 1C, dal 2007
    "oro_usd": oro,
    "eurusd": bce("EXR/M.USD.EUR.SP00.E"),          # dollari per 1 euro, fine mese
    "tasso_usd": yahoo_tasso("^IRX"),                # T-bill USA a 13 settimane, % annuo
    "tasso_eur": bce("FM/M.U2.EUR.RT.MM.EURIBOR3MD_.HSTA"),  # Euribor 3 mesi, % annuo
}
for k, v in dati.items():
    if isinstance(v, dict):
        print(k, len(v), min(v), max(v))
(QUI / "dati.json").write_text(json.dumps(dati))
