import pandas as pd
import yfinance as yf

TICKER = "LIFCO-B.ST"
DATUM = pd.Timestamp("2025-12-31")

# Fyll i från årsredovisningen, i MSEK. Lämna None för det du inte kontrollerat än.
arsredovisning = {
    "Total Revenue": 28251,        # Nettoomsättning
    "EBITDA": 7089,               # Om det inte redovisas: rörelseresultat + alla av- och nedskrivningar
    "Net Income": 3669,           # Resultat hänförligt till moderbolagets aktieägare
    "Stockholders Equity": 19137,  # Eget kapital hänförligt till moderbolagets aktieägare
    "Total Debt": 10999,           # Räntebärande skulder inkl. leasingskulder
}

t = yf.Ticker(TICKER)
inc, bal = t.income_stmt, t.balance_sheet

print(f"{'Post':<22}{'Yahoo':>10}{'Årsred.':>10}{'Avvikelse':>11}")
for post, ar_varde in arsredovisning.items():
    df = inc if post in inc.index else bal
    yahoo = df.loc[post, DATUM] / 1e6
    if ar_varde is None:
        print(f"{post:<22}{yahoo:>10,.0f}{'–':>10}")
    else:
        print(f"{post:<22}{yahoo:>10,.0f}{ar_varde:>10,.0f}{yahoo / ar_varde - 1:>11.1%}")

# Jämför även med Lifcos egen nettoskuld från APM-avsnittet
kassa = bal.loc["Cash And Cash Equivalents", DATUM] / 1e6
skuld = bal.loc["Total Debt", DATUM] / 1e6
leasing = bal.loc["Capital Lease Obligations", DATUM] / 1e6
print(f"\nNettoskuld inkl. leasing (vår): {skuld - kassa:,.0f}")
print(f"Nettoskuld exkl. leasing (vår): {skuld - kassa - leasing:,.0f}")
print("Lifcos egen nettoskuld: läs av i årsredovisningen")