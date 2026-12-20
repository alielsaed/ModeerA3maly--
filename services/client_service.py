from datetime import date
from database.db import DatabaseManager
from utils.date_helpers import calculate_next_renewal, format_date


class ClientService:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def list_clients(self, search: str = "", status_filter: str = "الكل") -> list[dict]:
        query = "SELECT * FROM clients WHERE 1=1"
        params = []
        if search.strip():
            like = f"%{search.strip()}%"
            query += " AND (name LIKE ? OR phone LIKE ? OR business_name LIKE ?)"
            params.extend([like, like, like])
        if status_filter and status_filter != "الكل":
            query += " AND subscription_status = ?"
            params.append(status_filter)
        query += " ORDER BY id DESC"
        with self.db.connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def get_client(self, client_id: int) -> dict | None:
        with self.db.connect() as conn:
            row = conn.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
            return dict(row) if row else None

    def add_client(self, data: dict) -> int:
        with self.db.connect() as conn:
            cur = conn.execute(
                """INSERT INTO clients (
                    name, phone, email, business_name, service_type, monthly_fee,
                    start_date, next_renewal_date, subscription_status, payment_status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    data["name"],
                    data.get("phone", ""),
                    data.get("email", ""),
                    data.get("business_name", ""),
                    data.get("service_type", ""),
                    float(data.get("monthly_fee", 0)),
                    data["start_date"],
                    data["next_renewal_date"],
                    data.get("subscription_status", "نشط"),
                    data.get("payment_status", "غير مدفوع"),
                    data.get("notes", ""),
                ),
            )
            return cur.lastrowid

    def update_client(self, client_id: int, data: dict):
        with self.db.connect() as conn:
            conn.execute(
                """UPDATE clients SET
                    name=?, phone=?, email=?, business_name=?, service_type=?, monthly_fee=?,
                    start_date=?, next_renewal_date=?, subscription_status=?, payment_status=?, notes=?
                WHERE id=?
""",
                (
                    data["name"],
                    data.get("phone", ""),
                    data.get("email", ""),
                    data.get("business_name", ""),
                    data.get("service_type", ""),
                    float(data.get("monthly_fee", 0)),
                    data["start_date"],
                    data["next_renewal_date"],
                    data.get("subscription_status", "نشط"),
                    data.get("payment_status", "غير مدفوع"),
                    data.get("notes", ""),
                    client_id,
                ),
            )

    def delete_client(self, client_id: int):
        with self.db.connect() as conn:
            conn.execute("DELETE FROM clients WHERE id = ?", (client_id,))

    def record_payment(
        self,
        client_id: int,
        amount: float,
        payment_date: str,
        payment_method: str = "نقدي",
        period_covered: str = "",
        notes: str = "",
        log_financial_tx: bool = True,
    ) -> int:
        with self.db.connect() as conn:
            cur = conn.execute(
                """INSERT INTO client_payments
                    (client_id, amount, payment_date, payment_method, period_covered, notes)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (client_id, float(amount), payment_date, payment_method, period_covered, notes),
            )
            conn.execute(
                "UPDATE clients SET payment_status = 'مدفوع' WHERE id = ?", (client_id,)
            )
            if log_financial_tx:
                client = conn.execute("SELECT name FROM clients WHERE id = ?", (client_id,)).fetchone()
                cname = client["name"] if client else ""
                conn.execute(
                    """INSERT INTO financial_transactions
                        (tx_type, category, client_id, project_ref, tx_date, amount, payment_method, description)
                    VALUES ('income', 'اشتراك عميل', ?, 'client', ?, ?, ?, ?)""",
                    (client_id, payment_date, float(amount), payment_method, f"دفعة عميل: {cname} {period_covered}".strip()),
                )
            return cur.lastrowid

    def get_payments(self, client_id: int) -> list[dict]:
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM client_payments WHERE client_id = ? ORDER BY payment_date DESC, id DESC",
                (client_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def renew_subscription(
        self,
        client_id: int,
        today: date | None = None,
        record_payment: bool = False,
        payment_method: str = "نقدي",
    ) -> str:
        """
        Renew subscription by 1 month:
        - If expired, start from today.
        - If active, extend from current next_renewal_date.
        - Never records payment unless record_payment=True (explicit user confirmation).
        """
        today = today or date.today()
        client = self.get_client(client_id)
        if not client:
            raise ValueError("العميل غير موجود")

        new_renewal = format_date(calculate_next_renewal(client["next_renewal_date"], today=today, months=1))
        new_payment_status = "مدفوع" if record_payment else client["payment_status"]

        with self.db.connect() as conn:
            conn.execute(
                "UPDATE clients SET next_renewal_date = ?, subscription_status = 'نشط', payment_status = ? WHERE id = ?",
                (new_renewal, new_payment_status, client_id),
            )
        if record_payment and float(client["monthly_fee"]) > 0:
            self.record_payment(
                client_id=client_id,
                amount=float(client["monthly_fee"]),
                payment_date=format_date(today),
                payment_method=payment_method,
                period_covered=f"حتى {new_renewal}",
                notes="تجديد اشتراك شهري",
            )
        return new_renewal
