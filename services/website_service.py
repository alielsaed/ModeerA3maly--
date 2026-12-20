from datetime import date, timedelta
from database.db import DatabaseManager
from utils.date_helpers import format_date, parse_date


class WebsiteService:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def list_websites(self, search: str = "") -> list[dict]:
        query = """
            SELECT w.*, c.name AS client_name
            FROM websites w
            LEFT JOIN clients c ON w.client_id = c.id
            WHERE 1=1
        """
        params = []
        if search.strip():
            like = f"%{search.strip()}%"
            query += " AND (w.site_name LIKE ? OR w.site_url LIKE ? OR c.name LIKE ?)"
            params.extend([like, like, like])
        query += " ORDER BY w.id DESC"
        with self.db.connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def get_website(self, website_id: int) -> dict | None:
        with self.db.connect() as conn:
            row = conn.execute("SELECT * FROM websites WHERE id = ?", (website_id,)).fetchone()
            return dict(row) if row else None

    def add_website(self, data: dict) -> int:
        with self.db.connect() as conn:
            cur = conn.execute(
                """INSERT INTO websites (
                    client_id, site_name, site_url, domain_registrar, domain_expiry_date,
                    hosting_provider, hosting_expiry_date, ssl_expiry_date, renewal_cost,
                    alert_days_before, status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    data.get("client_id"),
                    data["site_name"],
                    data.get("site_url", ""),
                    data.get("domain_registrar", ""),
                    data.get("domain_expiry_date") or None,
                    data.get("hosting_provider", ""),
                    data.get("hosting_expiry_date") or None,
                    data.get("ssl_expiry_date") or None,
                    float(data.get("renewal_cost", 0)),
                    int(data.get("alert_days_before", 30)),
                    data.get("status", "نشط"),
                    data.get("notes", ""),
                ),
            )
            return cur.lastrowid

    def update_website(self, website_id: int, data: dict):
        with self.db.connect() as conn:
            conn.execute(
                """UPDATE websites SET
                    client_id=?, site_name=?, site_url=?, domain_registrar=?, domain_expiry_date=?,
                    hosting_provider=?, hosting_expiry_date=?, ssl_expiry_date=?, renewal_cost=?,
                    alert_days_before=?, status=?, notes=?
                WHERE id=?
""",
                (
                    data.get("client_id"),
                    data["site_name"],
                    data.get("site_url", ""),
                    data.get("domain_registrar", ""),
                    data.get("domain_expiry_date") or None,
                    data.get("hosting_provider", ""),
                    data.get("hosting_expiry_date") or None,
                    data.get("ssl_expiry_date") or None,
                    float(data.get("renewal_cost", 0)),
                    int(data.get("alert_days_before", 30)),
                    data.get("status", "نشط"),
                    data.get("notes", ""),
                    website_id,
                ),
            )

    def delete_website(self, website_id: int):
        with self.db.connect() as conn:
            conn.execute("DELETE FROM websites WHERE id = ?", (website_id,))

    def record_renewal(
        self,
        website_id: int,
        item_type: str,
        new_expiry_date: str,
        cost: float = 0.0,
        renewal_date: str | None = None,
        notes: str = "",
    ):
        """item_type in ('domain', 'hosting', 'ssl'). Keeps full renewal history."""
        col_map = {
            "domain": "domain_expiry_date",
            "hosting": "hosting_expiry_date",
            "ssl": "ssl_expiry_date",
        }
        if item_type not in col_map:
            raise ValueError("نوع التجديد غير صحيح")
        col = col_map[item_type]
        renewal_date = renewal_date or format_date(date.today())

        with self.db.connect() as conn:
            row = conn.execute(f"SELECT {col} AS old_date FROM websites WHERE id = ?", (website_id,)).fetchone()
            if not row:
                raise ValueError("الموقع غير موجود")
            old_date = row["old_date"]
            conn.execute(
                f"UPDATE websites SET {col} = ? WHERE id = ?",
                (new_expiry_date, website_id),
            )
            conn.execute(
                """INSERT INTO website_renewals
                    (website_id, item_type, old_expiry_date, new_expiry_date, cost, renewal_date, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (website_id, item_type, old_date, new_expiry_date, float(cost), renewal_date, notes),
            )

    def get_renewal_history(self, website_id: int) -> list[dict]:
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM website_renewals WHERE website_id = ? ORDER BY renewal_date DESC, id DESC",
                (website_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_expiring_alerts(self, today: date | None = None) -> list[dict]:
        today = today or date.today()
        alerts = []
        for site in self.list_websites():
            days_before = int(site.get("alert_days_before") or 30)
            for item_type, label, field in [
                ("domain", "دومين", "domain_expiry_date"),
                ("hosting", "استضافة", "hosting_expiry_date"),
                ("ssl", "SSL", "ssl_expiry_date"),
            ]:
                val = site.get(field)
                if not val:
                    continue
                exp = parse_date(val)
                remaining = (exp - today).days
                if remaining <= days_before:
                    alerts.append({
                        "website_id": site["id"],
                        "site_name": site["site_name"],
                        "item_type": label,
                        "expiry_date": val,
                        "days_remaining": remaining,
                    })
        return sorted(alerts, key=lambda x: x["days_remaining"])
