from datetime import date, timedelta
from database.db import DatabaseManager


class DashboardService:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def get_summary(self, today: date | None = None) -> dict:
        today = today or date.today()
        today_str = today.strftime("%Y-%m-%d")
        month_prefix = today.strftime("%Y-%m")
        year_prefix = today.strftime("%Y")
        soon_str = (today + timedelta(days=30)).strftime("%Y-%m-%d")

        with self.db.connect() as conn:
            total_clients = conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
            active_clients = conn.execute(
                "SELECT COUNT(*) FROM clients WHERE subscription_status = 'نشط'"
            ).fetchone()[0]
            overdue_clients = conn.execute(
                "SELECT COUNT(*) FROM clients WHERE payment_status = 'متأخر' OR next_renewal_date < ?",
                (today_str,),
            ).fetchone()[0]

            monthly_income = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM financial_transactions "
                "WHERE tx_type = 'income' AND tx_date LIKE ?",
                (f"{month_prefix}%",),
            ).fetchone()[0]
            yearly_income = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM financial_transactions "
                "WHERE tx_type = 'income' AND tx_date LIKE ?",
                (f"{year_prefix}%",),
            ).fetchone()[0]
            monthly_expenses = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM financial_transactions "
                "WHERE tx_type = 'expense' AND tx_date LIKE ?",
                (f"{month_prefix}%",),
            ).fetchone()[0]

            sites_due = conn.execute(
                "SELECT COUNT(*) FROM websites WHERE "
                "(domain_expiry_date IS NOT NULL AND domain_expiry_date <= ?) OR "
                "(hosting_expiry_date IS NOT NULL AND hosting_expiry_date <= ?) OR "
                "(ssl_expiry_date IS NOT NULL AND ssl_expiry_date <= ?)",
                (soon_str, soon_str, soon_str),
            ).fetchone()[0]

            seo_due = conn.execute(
                "SELECT COUNT(*) FROM seo_projects WHERE next_renewal_date <= ? AND status = 'نشط'",
                (soon_str,),
            ).fetchone()[0]

            today_tasks = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE due_date = ? AND status != 'مكتملة'",
                (today_str,),
            ).fetchone()[0]
            overdue_tasks = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE due_date < ? AND status != 'مكتملة'",
                (today_str,),
            ).fetchone()[0]

            recent_tx = conn.execute(
                "SELECT tx_date, tx_type, category, amount, description "
                "FROM financial_transactions ORDER BY tx_date DESC, id DESC LIMIT 10"
            ).fetchall()

        return {
            "total_clients": total_clients,
            "active_clients": active_clients,
            "overdue_clients": overdue_clients,
            "monthly_income": float(monthly_income),
            "yearly_income": float(yearly_income),
            "monthly_expenses": float(monthly_expenses),
            "net_profit": float(monthly_income - monthly_expenses),
            "sites_due": sites_due,
            "seo_due": seo_due,
            "today_tasks": today_tasks,
            "overdue_tasks": overdue_tasks,
            "recent_transactions": [dict(r) for r in recent_tx],
        }
