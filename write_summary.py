"""Write summary.json, the small machine-readable record of the latest financial-conditions readings that the website
collects across trackers. Reads the files fcig_replicate.py and fcig_gs.py wrote; computes nothing new.
Past values are kept by git history of the file.

Per measure: target_period and data_through are the date of the reading; inputs_id changes when any input's as-of date or
the reading itself changes, so "no new data" can be told apart from new data that left the index unchanged.

Usage: python write_summary.py
"""
import csv
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVERS = ["FFR", "10Yr Treasury", "Mortgage Rate", "BBB", "Stock Market", "House Prices", "Dollar"]


def load(name):
    with open(os.path.join(HERE, name)) as f:
        return json.load(f) if name.endswith(".json") else list(csv.DictReader(f))


def fingerprint(*parts):
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:16]


def measure(id, label, value, unit, date, inputs_id, source, **extra):
    return {"id": id, "label": label, "value": value, "unit": unit, "reference_period": date, "target_period": date,
            "data_through": date, "inputs_id": inputs_id, "source": source, "provenance": "as_published", **extra}


def build():
    data, gs = load("data.json"), load("gs_data.json")
    rep, gsr = load("fcig_replication_daily.csv")[-1], load("fcig_gs_daily.csv")[-1]
    measures = []
    for k, years in (("3yr", "3"), ("1yr", "1")):
        parts = {c: float(rep[f"{k}|{c}"]) for c in DRIVERS}
        value = float(rep[f"{k}|FCI-G"])
        measures.append(measure(f"fcig_{k}", f"FCI-G, {years}-year lookback", value, "pp_gdp_growth", rep["date"],
                                fingerprint(data["asof"], value, parts), "model", components=parts))
    parts = {c[2:]: float(v) for c, v in gsr.items() if c.startswith("c_")}
    value = float(gsr["fci"])
    measures.append(measure("fci_gs", "Goldman-style FCI", value, "index", gsr["date"],
                            fingerprint(gs["asof"], value, parts), "model", components=parts))
    return {"schema": 1, "tracker": "fcig", "run_time": max(data["generated"], gs["generated"]), "status": "ok",
            "code_version": None, "measures": measures}


def main():
    path = os.path.join(HERE, "summary.json")
    with open(path, "w") as f:
        json.dump(build(), f, indent=1, allow_nan=False)
        f.write("\n")
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
