"""Compare two stock exports without modifying either system."""
import argparse
import csv
import sys


def read_stock(stream):
    result = {}
    rows = csv.DictReader(stream)
    if not {"sku", "qty"} <= set(rows.fieldnames or []):
        raise ValueError("Expected sku and qty columns")
    for row in rows:
        sku = (row["sku"] or "").strip()
        qty = (row["qty"] or "").strip()
        if not sku or sku in result or not qty.isdecimal():
            raise ValueError(f"Invalid or duplicate stock row at line {rows.line_num}")
        result[sku] = int(qty)
    if not result:
        raise ValueError("Empty stock export")
    return result


def compare(store, online):
    for sku in sorted(store.keys() | online.keys()):
        actual, listed = store.get(sku), online.get(sku)
        if actual == listed:
            continue
        if actual is None:
            issue = "verify missing store record"
        elif listed is None:
            issue = "check missing listing"
        elif listed > actual:
            issue = "oversell risk"
        else:
            issue = "underlisted"
        delta = listed - actual if None not in (actual, listed) else None
        yield sku, actual, listed, delta, issue


def audit(store, online, output):
    differences = list(compare(read_stock(store), read_stock(online)))
    writer = csv.writer(output)
    writer.writerow(["sku", "store", "online", "online_minus_store", "issue"])
    for sku, *data in differences:
        writer.writerow([("'" if sku.startswith(("=", "+", "-", "@")) else "") + sku, *data])
    return int(bool(differences))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store")
    parser.add_argument("online")
    args = parser.parse_args()
    try:
        with open(args.store, encoding="utf-8-sig", newline="") as a, open(
                args.online, encoding="utf-8-sig", newline="") as b:
            sys.exit(audit(a, b, sys.stdout))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
