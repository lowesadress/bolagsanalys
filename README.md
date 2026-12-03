# bolagsanalys

# Bolagsanalys

Ett Pythonverktyg som hämtar finansiell data för en grupp svenska börsbolag, räknar nyckeltal, jämför bolagen och skapar en Excelrapport med diagram och en regelbaserad sammanfattning.

Exemplet jämför fem svenska serieförvärvare: Lifco, Indutrade, Addtech, Lagercrantz och Storskogen.

## Vad verktyget gör

1. Hämtar resultaträkning, balansräkning och börsvärde från Yahoo Finance (yfinance).
2. Räknar nyckeltal: omsättningstillväxt (år för år och CAGR), EBITDA-marginal, ROE, P/E, nettoskuld/EBITDA (med och utan leasing) och EV/EBITDA.
3. Jämför bolagen mot gruppens median och rangordnar dem per nyckeltal.
4. Skapar en Excelrapport med jämförelsetabell, diagram, rådata och sammanfattning.
5. Skriver sammanfattningen med fasta regler, så att varje mening går att spåra till tabellen.

## Filer

| Fil | Innehåll |
|---|---|
| `nyckeltal.py` | Datahämtning och nyckeltal för ett bolag |
| `jamforelse.py` | Kör flera bolag, beräknar median och rang, sparar `jamforelse.csv` |
| `sammanfattning.py` | Regelbaserad sammanfattning |
| `rapport.py` | Bygger Excelrapporten |
| `kontroll.py` | Avstämning mot årsredovisning |
| `bolagsanalys.xlsx` | Exempelrapport |

## Kom igång

```
pip install -r requirements.txt
python jamforelse.py
python rapport.py
```

## Metodval

- **ROE** = nettoresultat hänförligt till moderbolagets aktieägare / genomsnittligt eget kapital hänförligt till moderbolagets aktieägare. Täljare och nämnare har samma avgränsning.
- **Nettoskuld** redovisas både med och utan leasingskulder, eftersom EBITDA enligt IFRS 16 räknas före leasingkostnader.
- **EV** = börsvärde + nettoskuld inklusive leasing + minoritetsintressen.
- **Ingen sammanvägd poäng.** En låg multipel betyder att aktien är billig, inte att bolaget är bättre. En totalpoäng skulle straffa kvalitet två gånger.
- **Brutna räkenskapsår** placeras i diagrammet på det kalenderår där flest månader infaller.

## Avstämning mot årsredovisning (Lifco 2025, MSEK)

| Post | Verktyget | Lifco | Kommentar |
|---|---|---|---|
| Nettoomsättning | 28 251 | 28 251 | Stämmer |
| Eget kapital | 19 137 | 19 137 | Stämmer |
| EBITDA | 7 021 | 7 089 | Lifco definierar EBITDA före förvärvskostnader |
| Räntebärande nettoskuld | 7 770 | 7 801 | Skillnaden motsvarar pensionsskulden |
| Total nettoskuld | 9 086 | 12 048 | Yahoo saknar skulder för sälj- och köpoptioner vid förvärv (2 930) |

**Slutsats:** Yahoos data räcker för att screena bolag, men underskattar skuldsättningen i förvärvsdrivna bolag. Med Lifcos egen definition blir nettoskuld/EBITDA 1,7 i stället för 1,3.

## Begränsningar

- Endast cirka fyra års historik.
- Ingen uppdelning mellan organisk och förvärvad tillväxt, vilket är centralt för serieförvärvare.
- Ingen justering för jämförelsestörande poster.
- Räkenskapsåren skiljer sig: Addtech och Lagercrantz har räkenskapsår april–mars.
- P/E bygger på dagens kurs och senaste helårsresultat, så vinstens ålder varierar mellan bolagen.
- EBITDA-baserade mått är inte meningsfulla för banker och försäkringsbolag.
- Endast svenska bolag som rapporterar i SEK.

## Datakälla

Yahoo Finance via biblioteket yfinance. Det är ett inofficiellt API som kan ändras eller begränsas utan förvarning.
