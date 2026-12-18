"""Come ti vede ChatGPT - raccolta delle risposte.

Fa ogni domanda di domande.json a ChatGPT, Gemini e Claude (con ricerca web
attiva, come nelle app), RIPETIZIONI volte ciascuna, e salva ogni risposta in
risultati/<motore>/<id>_<n>.json. Poi estrae da ogni risposta i marchi di
prosecco citati. Le risposte gia' salvate non vengono richieste di nuovo.

Chiavi (secret di GitHub): OPENAI_API_KEY, GEMINI_API_KEY, ANTHROPIC_API_KEY.
Un motore senza chiave viene saltato.
"""
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

QUI = pathlib.Path(__file__).parent
OUT = QUI / "risultati"
RIPETIZIONI = int(os.environ.get("RIPETIZIONI", "3"))

MODELLO_OPENAI = os.environ.get("MODELLO_OPENAI", "gpt-6.3-astra")
MODELLO_GEMINI = os.environ.get("MODELLO_GEMINI", "gemini-3.6-flash")
MODELLO_CLAUDE = os.environ.get("MODELLO_CLAUDE", "claude-sonnet-5-5")
MODELLO_ESTRAZIONE = os.environ.get("MODELLO_ESTRAZIONE", "claude-haiku-5-5")

PAESE = {"it": "IT", "en": "US"}


def post(url, corpo, intestazioni, tentativi=5):
    dati = json.dumps(corpo).encode()
    for t in range(tentativi):
        req = urllib.request.Request(url, data=dati, headers={"content-type": "application/json", **intestazioni})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            testo = e.read().decode(errors="replace")[:500]
            if e.code in (429, 500, 502, 503, 504, 529) and t < tentativi - 1:
                time.sleep(10 * (t + 1))
                continue
            raise RuntimeError(f"HTTP {e.code}: {testo}")
        except (urllib.error.URLError, TimeoutError) as e:
            if t < tentativi - 1:
                time.sleep(10 * (t + 1))
                continue
            raise RuntimeError(str(e))


def chiedi_openai(d):
    r = post("https://api.openai.com/v1/responses", {
        "model": MODELLO_OPENAI,
        "tools": [{"type": "web_search", "user_location": {"type": "approximate", "country": PAESE[d["lingua"]]}}],
        "input": d["testo"],
    }, {"authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})
    testo, fonti = [], []
    for item in r.get("output", []):
        if item.get("type") == "message":
            for c in item.get("content", []):
                if c.get("type") == "output_text":
                    testo.append(c.get("text", ""))
                    for a in c.get("annotations", []):
                        if a.get("type") == "url_citation":
                            fonti.append({"url": a.get("url"), "titolo": a.get("title")})
    return "\n".join(testo), fonti, r.get("model")


def chiedi_gemini(d):
    r = post(f"https://generativelanguage.googleapis.com/v1beta/models/{MODELLO_GEMINI}:generateContent", {
        "contents": [{"role": "user", "parts": [{"text": d["testo"]}]}],
        "tools": [{"google_search": {}}],
    }, {"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    cand = (r.get("candidates") or [{}])[0]
    testo = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []))
    fonti = [{"url": c["web"].get("uri"), "titolo": c["web"].get("title")}
             for c in cand.get("groundingMetadata", {}).get("groundingChunks", []) if "web" in c]
    return testo, fonti, r.get("modelVersion")


def chiedi_claude(d):
    messaggi = [{"role": "user", "content": d["testo"]}]
    testo, fonti, modello = [], [], None
    for _ in range(4):
        r = post("https://api.anthropic.com/v1/messages", {
            "model": MODELLO_CLAUDE,
            "max_tokens": 2000,
            "tools": [{"type": "web_search_20250305", "name": "web_search", "max_uses": 5,
                       "user_location": {"type": "approximate", "country": PAESE[d["lingua"]]}}],
            "messages": messaggi,
        }, {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"})
        modello = r.get("model")
        for b in r.get("content", []):
            if b.get("type") == "text":
                testo.append(b.get("text", ""))
                for c in b.get("citations") or []:
                    if c.get("url"):
                        fonti.append({"url": c.get("url"), "titolo": c.get("title")})
        if r.get("stop_reason") != "pause_turn":
            break
        messaggi = messaggi + [{"role": "assistant", "content": r["content"]}]
    return "".join(testo), fonti, modello


MOTORI = {
    "chatgpt": ("OPENAI_API_KEY", chiedi_openai),
    "gemini": ("GEMINI_API_KEY", chiedi_gemini),
    "claude": ("ANTHROPIC_API_KEY", chiedi_claude),
}

ISTRUZIONI_ESTRAZIONE = """Leggi la risposta di un assistente AI a una domanda sul vino.
Elenca, nell'ordine in cui compaiono, tutti i produttori, le cantine e i marchi di vino citati
(non negozi, siti, guide o consorzi: quelli vanno in "altri").
Per ognuno indica se la risposta lo consiglia davvero (true) o lo nomina soltanto (false),
e riporta in massimo 8 parole come lo descrive.
Rispondi SOLO con JSON valido in questa forma:
{"marchi": [{"nome": "...", "consigliato": true, "descrizione": "..."}], "altri": ["..."]}

DOMANDA: {domanda}

RISPOSTA:
{risposta}"""


def estrai(domanda, risposta):
    if not risposta.strip():
        return {"marchi": [], "altri": []}
    prompt = ISTRUZIONI_ESTRAZIONE.replace("{domanda}", domanda).replace("{risposta}", risposta[:12000])
    if os.environ.get("ANTHROPIC_API_KEY"):
        r = post("https://api.anthropic.com/v1/messages", {
            "model": MODELLO_ESTRAZIONE, "max_tokens": 1500,
            "messages": [{"role": "user", "content": prompt}],
        }, {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"})
        testo = "".join(b.get("text", "") for b in r.get("content", []) if b.get("type") == "text")
    else:
        r = post("https://api.openai.com/v1/responses", {"model": MODELLO_OPENAI, "input": prompt},
                 {"authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})
        testo = "".join(c.get("text", "") for i in r.get("output", []) if i.get("type") == "message"
                        for c in i.get("content", []) if c.get("type") == "output_text")
    testo = testo[testo.find("{"): testo.rfind("}") + 1]
    return json.loads(testo)


def lavora(motore, funzione, d, n):
    file = OUT / motore / f"{d['id']}_{n}.json"
    if file.exists():
        dati = json.loads(file.read_text())
        if "estrazione" in dati:
            return "gia' fatto"
    else:
        try:
            testo, fonti, modello = funzione(d)
        except Exception as e:  # una domanda fallita non ferma le altre
            print(f"  ERRORE {motore} {d['id']}_{n}: {e}", flush=True)
            return "errore"
        dati = {"motore": motore, "modello": modello, "domanda": d, "ripetizione": n,
                "data": time.strftime("%Y-%m-%d %H:%M"), "risposta": testo, "fonti": fonti}
    try:
        dati["estrazione"] = estrai(d["testo"], dati["risposta"])
    except Exception as e:
        print(f"  estrazione non riuscita {motore} {d['id']}_{n}: {e}", flush=True)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(dati, ensure_ascii=False, indent=1))
    return "ok"


def main():
    domande = json.loads((QUI / "domande.json").read_text())["domande"]
    solo = os.environ.get("SOLO_DOMANDE")  # es. "it01,it02" per una prova
    if solo:
        domande = [d for d in domande if d["id"] in solo.split(",")]
    lavori = []
    for motore, (chiave, funzione) in MOTORI.items():
        if not os.environ.get(chiave):
            print(f"{motore}: manca {chiave}, lo salto")
            continue
        for d in domande:
            for n in range(1, RIPETIZIONI + 1):
                lavori.append((motore, funzione, d, n))
    print(f"{len(lavori)} risposte da raccogliere")
    with ThreadPoolExecutor(max_workers=6) as ex:
        esiti = list(ex.map(lambda a: lavora(*a), lavori))
    for e in sorted(set(esiti)):
        print(f"{e}: {esiti.count(e)}")
    if esiti and esiti.count("errore") == len(esiti):
        sys.exit("Tutte le richieste sono fallite: controlla le chiavi e i nomi dei modelli.")


if __name__ == "__main__":
    main()
