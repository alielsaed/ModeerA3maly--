from datetime import date
from database.db import DatabaseManager
from utils.date_helpers import calculate_next_renewal, format_date


class SeoService:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def list_projects(self, search: str = "") -> list[dict]:
        query = """
            SELECT s.*, c.name AS client_name
            FROM seo_projects s
            LEFT JOIN clients c ON s.client_id = c.id
            WHERE 1=1
        """
        params = []
        if search.strip():
            like = f"%{search.strip()}%"
            query += " AND (s.site_name LIKE ? OR s.target_keywords LIKE ? OR c.name LIKE ?)"
            params.extend([like, like, like])
        query += " ORDER BY s.id DESC"
        with self.db.connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def add_project(self, data: dict) -> int:
        with self.db.connect() as conn:
            cur = conn.execute(
                """INSERT INTO seo_projects (
                    client_id, site_name, site_url, seo_service_type, monthly_fee,
                    start_date, next_renewal_date, target_keywords, status, progress_notes, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    data.get("client_id"),
                    data["site_name"],
                    data.get("site_url", ""),
                    data.get("seo_service_type", ""),
                    float(data.get("monthly_fee", 0)),
                    data["start_date"],
                    data["next_renewal_date"],
                    data.get("target_keywords", ""),
                    data.get("status", "نشط"),
                    data.get("progress_notes", ""),
                    data.get("notes", ""),
                ),
            )
            return cur.lastrowid

    def update_project(self, project_id: int, data: dict):
        with self.db.connect() as conn:
            conn.execute(
                """UPDATE seo_projects SET
                    client_id=?, site_name=?, site_url=?, seo_service_type=?, monthly_fee=?,
                    start_date=?, next_renewal_date=?, target_keywords=?, status=?, progress_notes=?, notes=?
                WHERE id=?
""",
                (
                    data.get("client_id"),
                    data["site_name"],
                    data.get("site_url", ""),
                    data.get("seo_service_type", ""),
                    float(data.get("monthly_fee", 0)),
                    data["start_date"],
                    data["next_renewal_date"],
                    data.get("target_keywords", ""),
                    data.get("status", "نشط"),
                    data.get("progress_notes", ""),
                    data.get("notes", ""),
                    project_id,
                ),
            )

    def delete_project(self, project_id: int):
        with self.db.connect() as conn:
            conn.execute("DELETE FROM seo_projects WHERE id = ?", (project_id,))

    def renew_project(self, project_id: int, today: date | None = None) -> str:
        today = today or date.today()
        with self.db.connect() as conn:
            row = conn.execute("SELECT next_renewal_date FROM seo_projects WHERE id = ?", (project_id,)).fetchone()
            if not row:
                raise ValueError("المشروع غير موجود")
            new_renewal = format_date(calculate_next_renewal(row["next_renewal_date"], today=today, months=1))
            conn.execute(
                "UPDATE seo_projects SET next_renewal_date = ?, status = 'نشط' WHERE id = ?",
                (new_renewal, project_id),
            )
            return new_renewal

    def record_payment(self, project_id: int, amount: float, payment_date: str, payment_method: str = "نقدي", notes: str = ""):
        with self.db.connect() as conn:
            conn.execute(
                """INSERT INTO seo_payments (seo_project_id, amount, payment_date, payment_method, notes)
                VALUES (?, ?, ?, ?, ?)""",
                (project_id, float(amount), payment_date, payment_method, notes),
            )

    def get_payments(self, project_id: int) -> list[dict]:
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM seo_payments WHERE seo_project_id = ? ORDER BY payment_date DESC, id DESC",
                (project_id,),
            ).fetchall()
            return [dict(r) for r in rows]
