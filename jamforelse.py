import pandas as pd
from nyckeltal import nyckeltal

# Kontrollera tickers på finance.yahoo.com om någon misslyckas
TICKERS = ["LIFCO-B.ST", "INDT.ST", "ADDT-B.ST", "LAGR-B.ST", "STOR-B.ST"]

# Hämta nyckeltal för varje bolag. Om ett bolag misslyckas fortsätter
# loopen med nästa i stället för att hela körningen stoppas.
rader = []
for ticker in TICKERS:
    try:
        rader.append(nyckeltal(ticker))
        print(f"OK: {ticker}")
    except Exception as e:
        print(f"Misslyckades: {ticker} ({e})")

tabell = pd.DataFrame(rader).set_index("Ticker")

# P/E är meningslöst vid förlust, så negativa värden sätts till tomt
tabell.loc[tabell["P/E"] <= 0, "P/E"] = float("nan")

siffror = tabell.select_dtypes("number")
median = siffror.median()


# Rangordning per nyckeltal. Observera att det inte finns något sammanvägt
# "bäst" här, se kommentaren nedan.
hogt_forst = ["Tillväxt senaste år", "CAGR", "EBITDA-marginal", "ROE"]
lagt_forst = ["P/E", "EV/EBITDA",
              "Nettoskuld/EBITDA (inkl. leasing)", "Nettoskuld/EBITDA (exkl. leasing)"]

rang = pd.DataFrame(index=tabell.index)
for kol in hogt_forst:
    rang[kol] = siffror[kol].rank(ascending=False, method="min").astype("Int64")
for kol in lagt_forst:
    rang[kol] = siffror[kol].rank(ascending=True, method="min").astype("Int64")

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", None)

print("\n=== NYCKELTAL ===")
print(tabell.round(3))
print("\n=== MEDIAN ===")
print(median.round(3))
print("\n=== RANG (1 = högst tillväxt/marginal/ROE, lägst multipel/skuld) ===")
print(rang)

# Sparas till fil så att steg 4 kan läsa härifrån i stället för att hämta från Yahoo
# igen. utf-8-sig gör att å, ä och ö visas rätt i Excel.
tabell.to_csv("jamforelse.csv", encoding="utf-8-sig")
print("\nSparat till jamforelse.csv")