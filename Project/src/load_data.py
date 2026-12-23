import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_data(path=ROOT / "data" / "source.csv"):
    games = []
    with open(path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            for field in ("Global_Sales", "NA_Sales", "EU_Sales"):
                row[field] = float(row[field])

            # У части релизов год записан как N/A.
            if row["Year"] == "N/A":
                row["Year"] = None
            else:
                row["Year"] = int(row["Year"])
            games.append(row)
    return games
