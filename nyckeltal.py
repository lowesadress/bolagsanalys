import yfinance as yf
import pandas as pd

TICKER = "LIFCO-B.ST"


# ---------- Hjälpfunktioner ----------

def rad(df, namn):
    """Hämtar en rad, till exempel 'Total Revenue', som en Series sorterad äldst
    först och utan tomma år. Saknas raden returneras en tom Series i stället
    för att programmet kraschar, vilket behövs för t.ex. försäkringsbolag."""
    if namn in df.index:
        return df.loc[namn].dropna().sort_index()
    return pd.Series(dtype=float)


def senaste(s, standard=float("nan")):
    """Returnerar senaste årets värde, eller ett standardvärde om serien är tom."""
    return s.iloc[-1] if len(s) > 0 else standard


# ---------- Nyckeltal ----------

def tillvaxt(omsattning):
    """Tillväxt år för år: (i år / förra året) - 1."""
    return omsattning.pct_change().dropna()


def cagr(omsattning):
    """Genomsnittlig årlig tillväxt över hela perioden.
    Med fyra år (2022-2025) blir det tre års CAGR."""
    antal_ar = len(omsattning) - 1
    if antal_ar < 1:
        return float("nan")
    return (omsattning.iloc[-1] / omsattning.iloc[0]) ** (1 / antal_ar) - 1


def ebitda_marginal(ebitda, omsattning):
    """EBITDA / omsättning för varje år. Pandas matchar åren automatiskt."""
    return ebitda / omsattning


def roe(nettoresultat, eget_kapital):
    """Nettoresultat / genomsnittligt eget kapital (ingående + utgående) / 2.
    Det första året blir tomt eftersom året innan saknas."""
    snitt_ek = (eget_kapital + eget_kapital.shift(1)) / 2
    return (nettoresultat / snitt_ek).dropna()


# ---------- Allt för ett bolag ----------

def nyckeltal(ticker):
    t = yf.Ticker(ticker)
    inc = t.income_stmt
    bal = t.balance_sheet
    borsvarde = t.info.get("marketCap")

    omsattning = rad(inc, "Total Revenue")
    ebitda = rad(inc, "EBITDA")
    nettoresultat = rad(inc, "Net Income")            # exkl. minoritetens andel
    eget_kapital = rad(bal, "Stockholders Equity")    # exkl. minoritetens andel

    # Nettoskuld räknas själv i stället för att använda Yahoos "Net Debt",
    # så att du vet exakt vad som ingår.
    total_skuld = senaste(rad(bal, "Total Debt"))              # inkl. leasing
    leasing = senaste(rad(bal, "Capital Lease Obligations"), 0)
    kassa = senaste(rad(bal, "Cash And Cash Equivalents"), 0)
    minoritet = senaste(rad(bal, "Minority Interest"), 0)

    nettoskuld_inkl = total_skuld - kassa
    nettoskuld_exkl = nettoskuld_inkl - leasing
    ebitda_senaste = senaste(ebitda)

    # EV använder nettoskuld inkl. leasing, eftersom EBITDA är räknad efter IFRS 16
    # (leasingkostnaden är redan borta ur EBITDA). Minoriteten läggs till eftersom
    # EBITDA omfattar 100 % av dotterbolagen.
    ev = borsvarde + nettoskuld_inkl + minoritet

    return {
        "Ticker": ticker,
        "Senaste räkenskapsår": str(omsattning.index[-1].date()) if len(omsattning) else "saknas",
        "Tillväxt senaste år": senaste(tillvaxt(omsattning)),
        "CAGR": cagr(omsattning),
        "EBITDA-marginal": senaste(ebitda_marginal(ebitda, omsattning)),
        "ROE": senaste(roe(nettoresultat, eget_kapital)),
        "P/E": borsvarde / senaste(nettoresultat),
        "Nettoskuld/EBITDA (inkl. leasing)": nettoskuld_inkl / ebitda_senaste,
        "Nettoskuld/EBITDA (exkl. leasing)": nettoskuld_exkl / ebitda_senaste,
        "EV/EBITDA": ev / ebitda_senaste,
    }


# ---------- Körs bara när du startar filen direkt ----------

if __name__ == "__main__":
    resultat = nyckeltal(TICKER)
    procent = ("Tillväxt", "CAGR", "EBITDA-marginal", "ROE")

    for namn, varde in resultat.items():
        if isinstance(varde, str):
            print(f"{namn}: {varde}")
        elif namn.startswith(procent):
            print(f"{namn:<36}{varde:>8.1%}")
        else:
            print(f"{namn:<36}{varde:>8.2f}x")