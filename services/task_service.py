from datetime import date
from database.db import DatabaseManager
from utils.date_helpers import format_date


class TaskService:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def list_tasks(self, view_filter: str = "الكل", status_filter: str = "الكل", today: date | None = None) -> list[dict]:
        today = today or date.today()
        today_str = format_date(today)

        query = """
            SELECT t.*, c.name AS client_name
            FROM tasks t
            LEFT JOIN clients c ON t.client_id = c.id
            WHERE 1=1
        """
        params = []
        if view_filter == "مهام اليوم":
            query += " AND t.due_date = ? AND t.status != 'مكتملة'"
            params.append(today_str)
        elif view_filter == "المهام القادمة":
            query += " AND t.due_date > ? AND t.status != 'مكتملة'"
            params.append(today_str)
        elif view_filter == "المهام المتأخرة":
            query += " AND t.due_date < ? AND t.status != 'مكتملة'"
            params.append(today_str)

        if status_filter and status_filter != "الكل":
            query += " AND t.status = ?"
            params.append(status_filter)

        query += " ORDER BY t.due_date ASC, t.id DESC"
        with self.db.connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def add_task(self, data: dict) -> int:
        with self.db.connect() as conn:
            cur = conn.execute(
                """INSERT INTO tasks (
                    title, description, client_id, project_type, project_id,
                    start_date, due_date, priority, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    data["title"],
                    data.get("description", ""),
                    data.get("client_id"),
                    data.get("project_type", ""),
                    data.get("project_id"),
                    data["start_date"],
                    data["due_date"],
                    data.get("priority", "متوسطة"),
                    data.get("status", "جديدة"),
                ),
            )
            return cur.lastrowid

    def update_task_status(self, task_id: int, new_status: str):
        allowed = {"جديدة", "قيد التنفيذ", "مكتملة", "مؤجلة"}
        if new_status not in allowed:
            raise ValueError("حالة المهمة غير صحيحة")
        with self.db.connect() as conn:
            conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (new_status, task_id))

    def delete_task(self, task_id: int):
        with self.db.connect() as conn:
            conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
