from datetime import date
from database.db import DatabaseManager
from utils.date_helpers import calculate_next_renewal, format_date


class GoogleAdsService:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def list_accounts(self, search: str = "") -> list[dict]:
        query = """
            SELECT g.*, c.name AS client_name
            FROM google_ads_accounts g
            LEFT JOIN clients c ON g.client_id = c.id
            WHERE 1=1
        """
        params = []
        if search.strip():
            like = f"%{search.strip()}%"
            query += " AND (g.business_name LIKE ? OR g.ads_account_id LIKE ? OR c.name LIKE ?)"
            params.extend([like, like, like])
        query += " ORDER BY g.id DESC"
        with self.db.connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def add_account(self, data: dict) -> int:
        with self.db.connect() as conn:
            cur = conn.execute(
                """INSERT INTO google_ads_accounts (
                    client_id, business_name, ads_account_id, campaign_type,
                    monthly_budget, management_fee, start_date, next_renewal_date,
                    account_status, payment_status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    data.get("client_id"),
                    data["business_name"],
                    data.get("ads_account_id", ""),
                    data.get("campaign_type", "بحث"),
                    float(data.get("monthly_budget", 0)),
                    float(data.get("management_fee", 0)),
                    data["start_date"],
                    data["next_renewal_date"],
                    data.get("account_status", "نشط"),
                    data.get("payment_status", "غير مدفوع"),
                    data.get("notes", ""),
                ),
            )
            return cur.lastrowid

    def update_account(self, account_id: int, data: dict):
        with self.db.connect() as conn:
            conn.execute(
                """UPDATE google_ads_accounts SET
                    client_id=?, business_name=?, ads_account_id=?, campaign_type=?,
                    monthly_budget=?, management_fee=?, start_date=?, next_renewal_date=?,
                    account_status=?, payment_status=?, notes=?
                WHERE id=?
""",
                (
                    data.get("client_id"),
                    data["business_name"],
                    data.get("ads_account_id", ""),
                    data.get("campaign_type", "بحث"),
                    float(data.get("monthly_budget", 0)),
                    float(data.get("management_fee", 0)),
                    data["start_date"],
                    data["next_renewal_date"],
                    data.get("account_status", "نشط"),
                    data.get("payment_status", "غير مدفوع"),
                    data.get("notes", ""),
                    account_id,
                ),
            )

    def delete_account(self, account_id: int):
        with self.db.connect() as conn:
            conn.execute("DELETE FROM google_ads_accounts WHERE id = ?", (account_id,))

    def save_monthly_log(
        self,
        ads_account_id: int,
        month_label: str,
        budget_spent: float,
        management_fee: float,
        payment_status: str = "غير مدفوع",
        performance_notes: str = "",
    ):
        """Stores independent monthly record (YYYY-MM) without overwriting other months."""
        with self.db.connect() as conn:
            conn.execute(
                """INSERT INTO google_ads_monthly_logs
                    (ads_account_id, month_label, budget_spent, management_fee, payment_status, performance_notes)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(ads_account_id, month_label) DO UPDATE SET
                    budget_spent = excluded.budget_spent,
                    management_fee = excluded.management_fee,
                    payment_status = excluded.payment_status,
                    performance_notes = excluded.performance_notes""",
                (ads_account_id, month_label, float(budget_spent), float(management_fee), payment_status, performance_notes),
            )

    def get_monthly_logs(self, ads_account_id: int) -> list[dict]:
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM google_ads_monthly_logs WHERE ads_account_id = ? ORDER BY month_label DESC",
                (ads_account_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def renew_account(self, account_id: int, today: date | None = None) -> str:
        today = today or date.today()
        with self.db.connect() as conn:
            row = conn.execute("SELECT next_renewal_date FROM google_ads_accounts WHERE id = ?", (account_id,)).fetchone()
            if not row:
                raise ValueError("الحساب غير موجود")
            new_renewal = format_date(calculate_next_renewal(row["next_renewal_date"], today=today, months=1))
            conn.execute(
                "UPDATE google_ads_accounts SET next_renewal_date = ?, account_status = 'نشط' WHERE id = ?",
                (new_renewal, account_id),
            )
            return new_renewal
