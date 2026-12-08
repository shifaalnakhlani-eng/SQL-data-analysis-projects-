from collections import Counter, defaultdict
import csv
import json
from decimal import Decimal as D
from pathlib import Path
import sqlite3

root = Path(__file__).resolve().parent

def read_csv(path, encoding="utf-8-sig"):
    with path.open(encoding=encoding, newline="") as source:
        return list(csv.DictReader(source))

def write(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body + "\n", encoding="utf-8")

def percent(count, total):
    return 100 * count / total

def churn():
    path = root / "01-SQL/customer-churn-analysis"
    rows = read_csv(path / "data/raw/Telco-Customer-Churn.csv")
    assert len(rows) == len({r["customerID"] for r in rows}) == 7043
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE telco_churn(customerID, Churn, ChurnFlag INTEGER, tenure INTEGER, "
                   "TenureGroup, Contract, PaymentMethod, InternetService, TechSupport, "
                   "MonthlyCharges REAL, TotalCharges REAL)")
        groups = ["0-12 months", "13-24 months", "25-48 months", "49-72 months"]
        for r in rows:
            tenure = int(r["tenure"])
            assert r["Churn"] in {"Yes", "No"} and (r["TotalCharges"].strip() or tenure == 0)
            r["TenureGroup"] = groups[sum(tenure > end for end in (12,24,48))]
        fields = ("customerID", "Churn", "Contract", "PaymentMethod", "InternetService", "TechSupport")
        db.executemany("INSERT INTO telco_churn VALUES (?,?,?,?,?,?,?,?,?,?,?)", [
            (r[fields[0]], r[fields[1]], int(r["Churn"] == "Yes"), int(r["tenure"]), r["TenureGroup"],
             *(r[f] for f in fields[2:]), float(r["MonthlyCharges"]),
             float(r["TotalCharges"].strip() or "0")) for r in rows])
        sql = (path / "sql/customer_churn_analysis.sql").read_text()
        actual = [db.execute(s).fetchall() for s in sql.split(";") if s.strip()]
        assert len(actual) == 8
        churned = sum(r["Churn"] == "Yes" for r in rows)
        assert actual[0] == [(len(rows), churned, round(percent(churned, len(rows)), 2))]
        summaries = []
        for statement, field in zip(actual[1:6], ("Contract","TenureGroup","PaymentMethod","InternetService","TechSupport")):
            counts = Counter(r[field] for r in rows)
            losses = Counter(r[field] for r in rows if r["Churn"] == "Yes")
            assert set(statement) == {(g, n, losses[g], round(percent(losses[g], n), 2)) for g,n in counts.items()}
            summaries.append(statement)
        for status, count, monthly, tenure, total in actual[6]:
            subset = [r for r in rows if r["Churn"] == status]
            assert count == len(subset)
            for field, result, precision in [("MonthlyCharges",monthly,2),("tenure",tenure,1),("TotalCharges",total,2)]:
                assert abs(result - sum(float(r[field].strip() or 0) for r in subset) / count) <= 0.5*10**(-precision)+1e-8
        expected = sorted(summaries[1], key=lambda r: r[2]/r[1], reverse=True)
        assert [(r[0],r[-1]) for r in actual[7]] == [(r[0], rank) for rank,r in enumerate(expected,1)]
        kpi = read_csv(path / "outputs/tables/overall_kpis.csv")[0]
        assert int(kpi["churned_customers"]) == churned
        report = {"title":"Telecom customer churn","subtitle":"IBM sample data · 7,043 customers",
          "cards":[["Total customers",f"{len(rows):,}"],["Churned",f"{churned:,}"],
                   ["Churn rate",f"{percent(churned,len(rows)):.2f}%"]],
          "panels":[{"title":title,"suffix":"%","rows":[[r[0], r[3]] for r in info]} for title,info in
                    zip(("Churn by contract","Churn by tenure","Churn by payment method","Churn by internet service"),summaries)],
          "note":"Descriptive churn shares within each group. The sample does not establish causes."}
        write(path / "reports/dashboard-data.json",json.dumps(report,ensure_ascii=False,indent=2))
    print("Telecom: all eight SQL statements independently reconciled against 7,043 source records.")

def zepto():
    path = root / "01-SQL/zepto-analysis"
    data = json.loads((path / "query-results.json").read_text())
    rows = read_csv(path / "zepto_v2.csv")
    valid = [r for r in rows if D(r["mrp"]) != 0]
    src = defaultdict(list)
    for row in valid:
        src[row["Category"]].append(row)
    assert len(rows) == data["statements"][0]["rows"][0]["count"]
    metrics = data["summary"]
    for r in metrics:
        category = src[r["category"]]
        assert r["skus"] == len(category)
        assert r["unavailable"] == sum(x["outOfStock"].lower()=="true" for x in category)
        assert D(r["sale_value"]) == sum(D(x["discountedSellingPrice"]) * int(x["availableQuantity"]) / 100 for x in category)
        assert int(r["grams"]) == sum(int(x["weightInGms"]) * int(x["availableQuantity"]) for x in category)
        assert abs(D(r["avg_discount"])-sum(D(x["discountPercent"]) for x in category)/len(category)) <= D("0.005")
    sale_value = sum(D(r["sale_value"]) for r in metrics)
    unavailable = sum(r["unavailable"] for r in metrics)
    report = {"title":"Zepto inventory snapshot","subtitle":"Catalog pricing, stock and stock value",
      "cards":[["Priced SKU rows",f"{len(valid):,}"],["Out-of-stock rows",f"{unavailable:,}"],["Stock at sale price",f"INR {sale_value:,.0f}"]],
      "panels":[{"title":"Top categories by stock value","suffix":" INR","rows":[[r["category"],float(r["sale_value"])] for r in metrics[:5]]},
                {"title":"Highest average listed discounts","suffix":"%","rows":[[r["category"],float(r["avg_discount"])] for r in sorted(metrics,key=lambda x:float(x["avg_discount"]),reverse=True)[:5]]}],
      "note":"Stock value equals available quantity times listed sale price. It is a snapshot measure."}
    write(path / "dashboard-data.json",json.dumps(report,ensure_ascii=False,indent=2))
    lead=metrics[0]
    leaders=[r["category"] for r in metrics if r["sale_value"] == lead["sale_value"]]
    leading=", ".join(leaders[:-1]) + " and " + leaders[-1] if len(leaders) > 1 else leaders[0]
    top_value=D(lead["sale_value"])
    leader_note = (f"{leading} share the highest category stock value at **INR {top_value:,.2f}** each."
                   if len(leaders) > 1 else f"{leading} has the highest category stock value at **INR {top_value:,.2f}**.")
    write(path / "business-insights.md",
          f"# Inventory findings\n\nThe original CSV contains {len(rows):,} rows. Removing {len(rows)-len(valid):,} zero-MRP entries leaves {len(valid):,} rows across {len(metrics)} categories. "
          f"{unavailable:,} rows ({percent(unavailable,len(valid)):.1f}%) are flagged out of stock.\n\n"
          f"Available stock valued at listed selling prices totals **INR {sale_value:,.2f}**. {leader_note} "
          "Use the stock-out list to review unavailable high-MRP items, and the weight totals to compare the handling volume across categories.\n\n"
          "The source is a catalog snapshot. Sales, realized revenue, margins, and demand trends require transaction or time-series data. Multiple SKU rows can share the same product name.")
    print(f"Zepto: {len(data['statements'])} statements and {len(metrics)} category results checked.")

churn()
zepto()
