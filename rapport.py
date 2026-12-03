import pandas as pd
import yfinance as yf
from datetime import date
from nyckeltal import rad
from sammanfattning import sammanfatta

FIL_IN = "jamforelse.csv"
FIL_UT = "bolagsanalys.xlsx"

PROCENT = ["Tillväxt senaste år", "CAGR", "EBITDA-marginal", "ROE"]
SKULD = ["Nettoskuld/EBITDA (inkl. leasing)", "Nettoskuld/EBITDA (exkl. leasing)"]
VARDERING = ["P/E", "EV/EBITDA"]

# ---------- 1. Jämförelsetabellen från steg 3, med medianen som sista rad ----------
tabell = pd.read_csv(FIL_IN, index_col="Ticker", encoding="utf-8-sig")
n = len(tabell)  # antal bolag
tabell_ut = tabell.copy()
tabell_ut.loc["Median"] = tabell.select_dtypes("number").median()

# ---------- 2. Rådata: omsättning, EBITDA och nettoresultat per år ----------
# Alla bolag är svenska (.ST) och rapporterar i SEK. Lägger du till utländska
# bolag måste du hantera valutan.
rader = []
for ticker in tabell.index:
    inc = yf.Ticker(ticker).income_stmt
    oms = rad(inc, "Total Revenue")
    ebitda = rad(inc, "EBITDA")
    nr = rad(inc, "Net Income")
    for datum in oms.index:
        rader.append({
            "Ticker": ticker,
            "Räkenskapsår slut": datum.date(),
            "Omsättning (MSEK)": oms[datum] / 1e6,
            "EBITDA (MSEK)": ebitda.get(datum, float("nan")) / 1e6,
            "Nettoresultat (MSEK)": nr.get(datum, float("nan")) / 1e6,
        })
    print(f"Rådata hämtad: {ticker}")

radata = pd.DataFrame(rader)
# Brutna räkenskapsår placeras på det kalenderår där flest månader ligger
radata["År"] = (pd.to_datetime(radata["Räkenskapsår slut"]) - pd.DateOffset(months=6)).dt.year
omsattning_per_ar = radata.pivot(index="År", columns="Ticker", values="Omsättning (MSEK)")
omsattning_per_ar = omsattning_per_ar[tabell.index]   # samma ordning som tabellen

# ---------- 3. Skriv Excelfilen ----------
with pd.ExcelWriter(FIL_UT, engine="xlsxwriter") as writer:
    bok = writer.book
    tabell_ut.to_excel(writer, sheet_name="Jämförelse")
    omsattning_per_ar.to_excel(writer, sheet_name="Diagram")
    radata.drop(columns="År").to_excel(writer, sheet_name="Rådata", index=False)

    f_procent = bok.add_format({"num_format": "0.0%"})
    f_multipel = bok.add_format({"num_format": '0.0"x"'})
    f_msek = bok.add_format({"num_format": "#,##0"})
    f_kursiv = bok.add_format({"italic": True, "font_color": "#595959"})

    # --- Flik 1: Jämförelse ---
    ark = writer.sheets["Jämförelse"]
    kolumner = list(tabell_ut.columns)
    ark.set_column(0, 0, 14)

    gron_hog = {"type": "3_color_scale", "min_color": "#F8696B",
                "mid_color": "#FFEB84", "max_color": "#63BE7B"}
    gron_lag = {"type": "3_color_scale", "min_color": "#63BE7B",
                "mid_color": "#FFEB84", "max_color": "#F8696B"}

    for i, kol in enumerate(kolumner, start=1):
        if kol in PROCENT:
            ark.set_column(i, i, len(kol) + 2, f_procent)
            ark.conditional_format(1, i, n, i, gron_hog)    # högt = gynnsamt
        elif kol in SKULD:
            ark.set_column(i, i, len(kol) + 2, f_multipel)
            ark.conditional_format(1, i, n, i, gron_lag)    # låg skuld = gynnsamt
        elif kol in VARDERING:
            ark.set_column(i, i, len(kol) + 4, f_multipel)
            # Multiplar får neutrala staplar: lågt är billigt, inte "bättre"
            ark.conditional_format(1, i, n, i, {"type": "data_bar", "bar_color": "#9DC3E6"})
        else:
            ark.set_column(i, i, len(kol) + 2)

    noter = [
        f"Källa: Yahoo Finance via yfinance. Rapport skapad {date.today()}.",
        "Räkenskapsåren skiljer sig mellan bolagen, se kolumnen Senaste räkenskapsår.",
        "Nettoskuld inkl. leasing = total skuld − kassa. EV = börsvärde + nettoskuld inkl. leasing + minoritet.",
        "Färgskala: grönt = gynnsamt. Multiplar visas med neutrala staplar eftersom lågt betyder billigt, inte bättre.",
        "Medianen räknas på bolagen ovan och omfattar inte färgskalan.",
        "I linjediagrammet placeras brutna räkenskapsår på det kalenderår där flest månader ligger.",
    ]
    for j, text in enumerate(noter):
        ark.write(n + 3 + j, 0, text, f_kursiv)

    # --- Flik 2: Diagram ---
    diag = writer.sheets["Diagram"]
    diag.set_column(0, 0, 8)
    diag.set_column(1, len(omsattning_per_ar.columns), 13, f_msek)
    antal_ar = len(omsattning_per_ar)

    linje = bok.add_chart({"type": "line"})
    for j, ticker in enumerate(omsattning_per_ar.columns, start=1):
        linje.add_series({
            "name": ["Diagram", 0, j],
            "categories": ["Diagram", 1, 0, antal_ar, 0],
            "values": ["Diagram", 1, j, antal_ar, j],
            "marker": {"type": "circle"},
        })
    linje.set_title({"name": "Omsättning per räkenskapsår (MSEK)"})
    linje.set_y_axis({"num_format": "#,##0"})
    diag.insert_chart("H2", linje, {"x_scale": 1.4, "y_scale": 1.2})

    k = kolumner.index("EBITDA-marginal") + 1
    stapel = bok.add_chart({"type": "column"})
    stapel.add_series({
        "name": "EBITDA-marginal",
        "categories": ["Jämförelse", 1, 0, n, 0],
        "values": ["Jämförelse", 1, k, n, k],
        "data_labels": {"value": True, "num_format": "0.0%"},
    })
    stapel.set_title({"name": "EBITDA-marginal, senaste räkenskapsår"})
    stapel.set_y_axis({"num_format": "0%"})
    stapel.set_legend({"none": True})
    diag.insert_chart("H20", stapel, {"x_scale": 1.4, "y_scale": 1.2})

    # --- Flik 3: Rådata ---
    ra = writer.sheets["Rådata"]
    ra.set_column(0, 1, 18)
    ra.set_column(2, 4, 20, f_msek)

    # --- Flik 4: Sammanfattning ---
    sam = bok.add_worksheet("Sammanfattning")
    sam.set_column(0, 0, 120)
    f_rubrik = bok.add_format({"bold": True, "font_size": 14})
    f_text = bok.add_format({"text_wrap": True, "valign": "top"})
    sam.write(0, 0, "Sammanfattning", f_rubrik)
    for j, mening in enumerate(sammanfatta(tabell), start=2):
        sam.write(j, 0, mening, f_text)
    sam.activate()   # filen öppnas på den här fliken

print(f"\nKlart: {FIL_UT}")