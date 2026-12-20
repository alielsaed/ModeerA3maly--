from datetime import date
from database.db import DatabaseManager
from utils.date_helpers import format_date


class FinanceService:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def list_transactions(
        self, tx_type: str = "الكل", month_prefix: str = "", search: str = ""
    ) -> list[dict]:
        query = """
            SELECT ft.*, c.name AS client_name
            FROM financial_transactions ft
            LEFT JOIN clients c ON ft.client_id = c.id
            WHERE 1=1
        """
        params = []
        if tx_type == "إيراد":
            query += " AND ft.tx_type = 'income'"
        elif tx_type == "مصروف":
            query += " AND ft.tx_type = 'expense'"
        if month_prefix.strip():
            query += " AND ft.tx_date LIKE ?"
            params.append(f"{month_prefix.strip()}%")
        if search.strip():
            like = f"%{search.strip()}%"
            query += " AND (ft.category LIKE ? OR ft.description LIKE ? OR c.name LIKE ?)"
            params.extend([like, like, like])
        query += " ORDER BY ft.tx_date DESC, ft.id DESC"
        with self.db.connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def add_transaction(self, data: dict) -> int:
        tx_type = data.get("tx_type", "income")
        if tx_type not in ("income", "expense"):
            raise ValueError("نوع العملية غير صحيح")
        with self.db.connect() as conn:
            cur = conn.execute(
                """INSERT INTO financial_transactions (
                    tx_type, category, client_id, project_ref,
                    tx_date, amount, payment_method, description
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    tx_type,
                    data.get("category", ""),
                    data.get("client_id"),
                    data.get("project_ref", ""),
                    data.get("tx_date") or format_date(date.today()),
                    float(data.get("amount", 0)),
                    data.get("payment_method", "نقدي"),
                    data.get("description", ""),
                ),
            )
            return cur.lastrowid

    def delete_transaction(self, tx_id: int):
        with self.db.connect() as conn:
            conn.execute("DELETE FROM financial_transactions WHERE id = ?", (tx_id,))

    def get_financial_report(self, today: date | None = None) -> dict:
        today = today or date.today()
        day_str = format_date(today)
        month_prefix = today.strftime("%Y-%m")
        year_prefix = today.strftime("%Y")

        with self.db.connect() as conn:
            def _sum(tx_type: str, date_like: str) -> float:
                val = conn.execute(
                    "SELECT COALESCE(SUM(amount), 0) FROM financial_transactions "
                    "WHERE tx_type = ? AND tx_date LIKE ?",
                    (tx_type, date_like),
                ).fetchone()[0]
                return float(val)

            daily_income = _sum("income", f"{day_str}%")
            monthly_income = _sum("income", f"{month_prefix}%")
            yearly_income = _sum("income", f"{year_prefix}%")
            monthly_expenses = _sum("expense", f"{month_prefix}%")
            yearly_expenses = _sum("expense", f"{year_prefix}%")

            unpaid_clients = float(
                conn.execute(
                    "SELECT COALESCE(SUM(monthly_fee), 0) FROM clients "
                    "WHERE subscription_status = 'نشط' AND payment_status != 'مدفوع'"
                ).fetchone()[0]
            )

            by_client = [
                dict(r) for r in conn.execute(
                    """SELECT COALESCE(c.name, 'عام / غير مرتبط') AS client_name,
                        COALESCE(SUM(CASE WHEN ft.tx_type='income' THEN ft.amount ELSE 0 END), 0) AS income,
                        COALESCE(SUM(CASE WHEN ft.tx_type='expense' THEN ft.amount ELSE 0 END), 0) AS expense
                    FROM financial_transactions ft
                    LEFT JOIN clients c ON ft.client_id = c.id
                    GROUP BY ft.client_id
                    ORDER BY income DESC"""
                ).fetchall()
            ]

            by_category = [
                dict(r) for r in conn.execute(
                    """SELECT COALESCE(NULLIF(category, ''), 'غير مصنف') AS category,
                        COALESCE(SUM(CASE WHEN tx_type='income' THEN amount ELSE 0 END), 0) AS income,
                        COALESCE(SUM(CASE WHEN tx_type='expense' THEN amount ELSE 0 END), 0) AS expense
                    FROM financial_transactions
                    GROUP BY category
                    ORDER BY income DESC"""
                ).fetchall()
            ]

        return {
            "daily_income": daily_income,
            "monthly_income": monthly_income,
            "yearly_income": yearly_income,
            "monthly_expenses": monthly_expenses,
            "yearly_expenses": yearly_expenses,
            "monthly_net_profit": monthly_income - monthly_expenses,
            "yearly_net_profit": yearly_income - yearly_expenses,
            "unpaid_clients_total": unpaid_clients,
            "by_client": by_client,
            "by_category": by_category,
        }
