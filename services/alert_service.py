from datetime import date
from database.db import DatabaseManager
from utils.date_helpers import parse_date


class AlertService:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def get_alert_thresholds(self) -> list[int]:
        with self.db.connect() as conn:
            row = conn.execute("SELECT value FROM settings WHERE key = 'alert_days'").fetchone()
            raw = row["value"] if row else "30,15,7,1"
        thresholds = []
        for part in raw.split(","):
            part = part.strip()
            if part.isdigit():
                thresholds.append(int(part))
        return sorted(set(thresholds), reverse=True) or [30, 15, 7, 1]

    def collect_alerts(self, today: date | None = None, max_days: int | None = None) -> list[dict]:
        today = today or date.today()
        thresholds = self.get_alert_thresholds()
        limit_days = max_days if max_days is not None else max(thresholds)
        alerts = []

        with self.db.connect() as conn:
            # 1. Client subscriptions
            for c in conn.execute("SELECT id, name, next_renewal_date FROM clients WHERE subscription_status = 'نشط'").fetchall():
                rem = (parse_date(c["next_renewal_date"]) - today).days
                if rem <= limit_days:
                    alerts.append({
                        "type": "اشتراك عميل",
                        "title": c["name"],
                        "due_date": c["next_renewal_date"],
                        "days_remaining": rem,
                    })

            # 2. Websites (domain, hosting, ssl)
            for w in conn.execute("SELECT id, site_name, domain_expiry_date, hosting_expiry_date, ssl_expiry_date, alert_days_before FROM websites").fetchall():
                site_limit = max(limit_days, int(w["alert_days_before"] or 30))
                for label, col in [("دومين", "domain_expiry_date"), ("استضافة", "hosting_expiry_date"), ("SSL", "ssl_expiry_date")]:
                    val = w[col]
                    if not val:
                        continue
                    rem = (parse_date(val) - today).days
                    if rem <= site_limit:
                        alerts.append({
                            "type": label,
                            "title": w["site_name"],
                            "due_date": val,
                            "days_remaining": rem,
                        })

            # 3. SEO projects
            for s in conn.execute("SELECT id, site_name, next_renewal_date FROM seo_projects WHERE status = 'نشط'").fetchall():
                rem = (parse_date(s["next_renewal_date"]) - today).days
                if rem <= limit_days:
                    alerts.append({
                        "type": "SEO وأرشفة",
                        "title": s["site_name"],
                        "due_date": s["next_renewal_date"],
                        "days_remaining": rem,
                    })

            # 4. Google Ads accounts
            for g in conn.execute("SELECT id, business_name, next_renewal_date FROM google_ads_accounts WHERE account_status = 'نشط'").fetchall():
                rem = (parse_date(g["next_renewal_date"]) - today).days
                if rem <= limit_days:
                    alerts.append({
                        "type": "Google Ads",
                        "title": g["business_name"],
                        "due_date": g["next_renewal_date"],
                        "days_remaining": rem,
                    })

            # 5. Overdue tasks
            for t in conn.execute("SELECT id, title, due_date FROM tasks WHERE status != 'مكتملة'").fetchall():
                rem = (parse_date(t["due_date"]) - today).days
                if rem < 0:
                    alerts.append({
                        "type": "مهمة متأخرة",
                        "title": t["title"],
                        "due_date": t["due_date"],
                        "days_remaining": rem,
                    })

        return sorted(alerts, key=lambda x: x["days_remaining"])
