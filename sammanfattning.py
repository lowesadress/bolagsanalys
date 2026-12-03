import pandas as pd

KVALITET = ["CAGR", "EBITDA-marginal", "ROE"]
SKULD = "Nettoskuld/EBITDA (inkl. leasing)"


def pct(x):
    return f"{x:.1%}".replace(".", ",")


def mult(x):
    return f"{x:.1f}x".replace(".", ",")

def lista(ord):
    return ord[0] if len(ord) == 1 else ", ".join(ord[:-1]) + " och " + ord[-1]


def sammanfatta(tabell):
    """Bygger sammanfattande meningar med fasta regler. Inget AI-anrop, så varje
    mening går att spåra till en jämförelse i tabellen."""
    t = tabell.drop(index="Median", errors="ignore")
    med = t.select_dtypes("number").median()
    text = []

    # Regel 1: högst och lägst marginal
    hog, lag = t["EBITDA-marginal"].idxmax(), t["EBITDA-marginal"].idxmin()
    text.append(
        f"{hog} har högst EBITDA-marginal i gruppen ({pct(t.loc[hog, 'EBITDA-marginal'])}) "
        f"och {lag} lägst ({pct(t.loc[lag, 'EBITDA-marginal'])}). "
        f"Medianen är {pct(med['EBITDA-marginal'])}."
    )

    # Regel 2: snabbast tillväxt och eventuell krympande omsättning
    snabb = t["CAGR"].idxmax()
    text.append(f"{snabb} har växt snabbast, med en CAGR på {pct(t.loc[snabb, 'CAGR'])}.")
    krympande = t.index[t["CAGR"] < 0].tolist()
    if krympande:
        text.append(f"{lista(krympande)} har minskat sin omsättning över perioden.")

    # Regel 3: högst ROE
    b = t["ROE"].idxmax()
    text.append(f"{b} har högst ROE ({pct(t.loc[b, 'ROE'])}).")

    # Regel 4: låg värdering jämförs med kvalitet, så att "billigt" inte tolkas som "bra"
    for bolag in t.index:
        pe = t.loc[bolag, "P/E"]
        if pd.notna(pe) and pe < med["P/E"]:
            svaga = [k for k in KVALITET if t.loc[bolag, k] < med[k]]
            mening = f"{bolag} handlas under gruppens median-P/E ({mult(pe)} mot {mult(med['P/E'])})"
            if len(svaga) >= 2:
                mening += (f", men ligger också under medianen för {lista(svaga)}. "
                           "Den lägre värderingen behöver därför inte betyda att aktien är undervärderad.")
            elif len(svaga) == 0:
                mening += (", trots att bolaget ligger över medianen för samtliga kvalitetsmått. "
                           "Jämförelsen är relativ och säger inget om huruvida gruppen som helhet är rimligt värderad.")
            else:
                mening += "."
            text.append(mening)

    # Regel 5: högst skuldsättning
    s = t[SKULD].idxmax()
    text.append(f"{s} har högst skuldsättning, med nettoskuld/EBITDA på {mult(t.loc[s, SKULD])} inklusive leasing.")

    # Regel 6: varning om räkenskapsåren skiljer sig
    if t["Senaste räkenskapsår"].nunique() > 1:
        text.append("Bolagens senaste räkenskapsår slutar vid olika datum, "
                    "vilket gör jämförelsen något mindre exakt.")

    return text


if __name__ == "__main__":
    tabell = pd.read_csv("jamforelse.csv", index_col="Ticker", encoding="utf-8-sig")
    for mening in sammanfatta(tabell):
        print("-", mening)