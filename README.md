# Sommelier da Divano · robot dei caroselli

Ogni notte il robot legge il piano editoriale (Google Sheet), prende i post **approvati** dei prossimi 7 giorni e prepara i caroselli nello stile della pagina. Make li pubblica su Instagram all'orario stabilito.

## Come si usa

1. **Scrivi il post nel foglio** e metti lo stato su `approvato`. Finché è `bozza` il robot non lo tocca.
2. **Foto**: nella colonna `foto_cerca` scrivi in inglese cosa cercare (es. `red wine glass candle`). Il robot sceglie la foto verticale più apprezzata su Pixabay, licenza libera anche per uso commerciale, e mette il credito in fondo alla caption.
3. **Foto ufficiali**: per le foto che hai il permesso di usare, caricale in `foto-ufficiali/` con il nome del vino (es. `sassicaia.jpg`) e scrivi lo stesso nome nella colonna `vino`. Accanto metti un file di testo con lo stesso nome (es. `sassicaia.txt`) con la fonte da mostrare sotto la foto, per esempio `Foto: Tenuta San Guido`. Da quel momento il robot usa sempre quella.
4. **Correzioni**: se modifichi un post già preparato, la notte dopo il robot lo rifà da solo.

## Le slide (colonne slide_2 … slide_8)

| Tipo | Come scriverla |
|---|---|
| Testo | `testo \| piccolo titolo \| titolo \| testo` |
| Numero grande | `numero \| piccolo titolo \| 60 m \| testo` |
| Lista | `lista \| piccolo titolo \| titolo \| voce = valore ; voce = valore` |
| Quiz | `quiz \| 1 di 5 \| domanda \| risposta A \| risposta B` |
| Risposte | `risposte \| 1 = risposta ; 2 = risposta \| testo finale` |
| Chiusura | `chiusura \| titolo \| testo` |

La copertina si fa dalle colonne `titolo`, `sottotitolo`, `disegno` (thermo, stones, sea, label, hills, coupe, quiz) e `timbro`. Le foto vanno solo in copertina, al posto del disegno: una bottiglia scontornata (PNG o fondo bianco) appoggiata sulla carta, una foto ambientata nella polaroid, o tutte e due insieme. Non ci sono slide fatte solo di una foto.

## Dove guardare

- `uscita/AAAA-MM-GG/` le slide pronte e `manifest.json` (letto da Make)
- `uscita/ultimo-giro.json` cosa ha fatto il robot l'ultima notte ed eventuali errori
