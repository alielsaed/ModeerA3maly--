from datetime import date
from database.db import DatabaseManager
from utils.date_helpers import format_date


class InvoiceService:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def generate_invoice_number(self, issue_date: str | None = None) -> str:
        year = (issue_date or format_date(date.today()))[:4]
        with self.db.connect() as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM invoices WHERE invoice_number LIKE ?",
                (f"INV-{year}-%",),
            ).fetchone()[0]
        return f"INV-{year}-{count + 1:04d}"

    def create_invoice(
        self,
        client_name: str,
        items: list[dict],
        client_id: int | None = None,
        issue_date: str | None = None,
        payment_status: str = "غير مدفوعة",
        notes: str = "",
        invoice_number: str | None = None,
    ) -> int:
        if not client_name.strip():
            raise ValueError("اسم العميل مطلوب")
        if not items:
            raise ValueError("يجب إضافة بند واحد على الأقل للفاتورة")

        issue_date = issue_date or format_date(date.today())
        inv_num = invoice_number or self.generate_invoice_number(issue_date)
        total = sum(float(it.get("amount", 0)) for it in items)

        with self.db.connect() as conn:
            cur = conn.execute(
                """INSERT INTO invoices (
                    invoice_number, client_id, client_name_snapshot,
                    issue_date, total_amount, payment_status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (inv_num, client_id, client_name.strip(), issue_date, total, payment_status, notes),
            )
            inv_id = cur.lastrowid
            for it in items:
                conn.execute(
                    "INSERT INTO invoice_items (invoice_id, description, amount) VALUES (?, ?, ?)",
                    (inv_id, it.get("description", ""), float(it.get("amount", 0))),
                )
            return inv_id

    def list_invoices(self, search: str = "") -> list[dict]:
        query = "SELECT * FROM invoices WHERE 1=1"
        params = []
        if search.strip():
            like = f"%{search.strip()}%"
            query += " AND (invoice_number LIKE ? OR client_name_snapshot LIKE ?)"
            params.extend([like, like])
        query += " ORDER BY issue_date DESC, id DESC"
        with self.db.connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def get_invoice(self, invoice_id: int) -> dict | None:
        with self.db.connect() as conn:
            row = conn.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
            if not row:
                return None
            inv = dict(row)
            items = conn.execute(
                "SELECT description, amount FROM invoice_items WHERE invoice_id = ? ORDER BY id ASC",
                (invoice_id,),
            ).fetchall()
            inv["items"] = [dict(i) for i in items]
            return inv

    def delete_invoice(self, invoice_id: int):
        with self.db.connect() as conn:
            conn.execute("DELETE FROM invoices WHERE id = ?", (invoice_id,))
