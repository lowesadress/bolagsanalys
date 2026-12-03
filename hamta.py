import yfinance as yf
import pandas as pd

# Visa alla rader och kolumner i stället för att korta ner utskriften
pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

t = yf.Ticker("LIFCO-B.ST")

print("=== RESULTATRÄKNING ===")
print(t.income_stmt)

print("\n=== BALANSRÄKNING ===")
print(t.balance_sheet)

print("\n=== BÖRSVÄRDE ===")
print(t.info.get("marketCap"), t.info.get("currency"))