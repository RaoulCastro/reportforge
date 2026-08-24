import sys, csv, sqlite3, threading, http.server, socketserver, json, time
sys.path.insert(0, "/home/claude/reportforge")

from reportforge import ReportSpec, Theme, GridConfig, TextBlock, SpacerBlock, Report
from reportforge.connectors import CSVConnector, SQLConnector, APIConnector

# ---------------------------------------------------------------- CSV ----
csv_path = "/home/claude/reportforge/out/ventes.csv"
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["produit", "region", "ca", "unites"])
    w.writerow(["Essentiel", "Bujumbura", "12500", "120"])
    w.writerow(["Essentiel", "Gitega", "8200", "80"])
    w.writerow(["Confort", "Bujumbura", "21000", "60"])
    w.writerow(["Confort", "Gitega", "15400", "45"])
    w.writerow(["Premium", "Bujumbura", "33000", "22"])

csv_conn = CSVConnector(csv_path)
csv_rs = csv_conn.records()
assert isinstance(csv_rs.records[0]["ca"], int), "coercion numerique CSV en echec"
table_from_csv = csv_rs.to_table_block(col_span=6, title="Ventes (source CSV)",
                                        col_align=["left", "left", "right", "right"])
chart_from_csv = csv_rs.to_chart_block(category_field="produit", value_fields=["ca"],
                                        chart_type="bar", col_span=6, title="CA par produit (CSV)")

# ---------------------------------------------------------------- SQL ----
db_path = "/home/claude/reportforge/out/ventes.db"
import os
if os.path.exists(db_path):
    os.remove(db_path)
con = sqlite3.connect(db_path)
con.execute("CREATE TABLE ventes (region TEXT, mois TEXT, ca REAL)")
con.executemany("INSERT INTO ventes VALUES (?,?,?)", [
    ("Bujumbura", "Juillet", 92000), ("Bujumbura", "Aout", 96500), ("Bujumbura", "Sept", 96000),
    ("Gitega", "Juillet", 41000), ("Gitega", "Aout", 43500), ("Gitega", "Sept", 45200),
])
con.commit()
con.close()

sql_conn = SQLConnector(sqlite_path=db_path)
sql_rs = sql_conn.query("SELECT region, mois, ca FROM ventes ORDER BY region, mois")
stat_from_sql = sql_rs.to_stat_block(value_field="ca", agg="sum", label="CA total (SQL)", unit="BIF",
                                      col_span=4, value_format="{:,.0f}")
calc_from_sql = sql_rs.to_calc_block(value_field="ca", agg="mean", label="CA moyen / releve", unit="BIF",
                                      col_span=4, value_format="{:,.0f}")
chart_from_sql = sql_rs.to_chart_block(category_field="mois", value_fields=["ca"], chart_type="line",
                                        col_span=8, title="CA mensuel Bujumbura (SQL)")
sql_conn.close()

# ---------------------------------------------------------------- API ----
class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        payload = {"data": {"results": [
            {"region": "Bujumbura", "clients": 138, "ca": 284500},
            {"region": "Gitega", "clients": 64, "ca": 129300},
            {"region": "Ngozi", "clients": 41, "ca": 88100},
        ]}}
        body = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

srv = socketserver.TCPServer(("127.0.0.1", 8932), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.3)

api_conn = APIConnector("http://127.0.0.1:8932/ventes", json_path="data.results",
                         headers={"X-Test": "1"})
api_rs = api_conn.records()
stat_from_api = api_rs.to_stat_block(value_field="clients", agg="sum", label="Clients totaux (API)",
                                      col_span=4)
table_from_api = api_rs.to_table_block(col_span=12, title="Detail par region (API)",
                                        col_align=["left", "right", "right"],
                                        number_format={1: "{:,.0f}", 2: "{:,.0f}"})
srv.shutdown()

# --------------------------------------------------------- RAPPORT -----
spec = ReportSpec(title="Rapport multi-sources", subtitle="CSV + SQL + API dans un seul document",
                   theme=Theme(primary="#1F3A5F"), grid=GridConfig(columns=12))
spec.add(TextBlock(col_span=12, level="heading", content="Source CSV"))
spec.add(table_from_csv)
spec.add(chart_from_csv)
spec.add(SpacerBlock(col_span=12, height_mm=3))
spec.add(TextBlock(col_span=12, level="heading", content="Source SQL (SQLite)"))
spec.add(stat_from_sql)
spec.add(calc_from_sql)
spec.add(chart_from_sql)
spec.add(SpacerBlock(col_span=12, height_mm=3))
spec.add(TextBlock(col_span=12, level="heading", content="Source API"))
spec.add(stat_from_api)
spec.add(table_from_api)

report = Report(spec)
paths = report.export_all("/home/claude/reportforge/out/rapport_multisource")
for fmt, p in paths.items():
    print(fmt, "->", p)
print("OK - tous les connecteurs fonctionnent")
