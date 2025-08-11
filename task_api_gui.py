import json
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
import requests

DEFAULT_BASE = "http://127.0.0.1:8000/api"


class ApiClient:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.access = None
        self.refresh = None

    def _headers(self):
        h = {"Content-Type": "application/json"}
        if self.access:
            h["Authorization"] = f"Bearer {self.access}"
        return h

    def register(self, username, password):
        url = f"{self.base_url}/auth/register/"
        return requests.post(url, json={"username": username, "password": password})

    def login(self, username, password):
        url = f"{self.base_url}/auth/login/"
        res = requests.post(url, json={"username": username, "password": password})
        if res.ok:
            data = res.json()
            self.access = data.get("access")
            self.refresh = data.get("refresh")
        return res

    def refresh_token(self):
        url = f"{self.base_url}/auth/refresh/"
        res = requests.post(url, json={"refresh": self.refresh})
        if res.ok:
            self.access = res.json().get("access")
        return res

    def logout(self):
        url = f"{self.base_url}/auth/logout/"
        return requests.post(url, headers=self._headers(), json={"refresh": self.refresh})

    def create_task(self, title, description="", due_date=None, status="pending"):
        url = f"{self.base_url}/tasks/"
        payload = {"title": title, "description": description, "status": status}
        if due_date:
            payload["due_date"] = due_date
        return requests.post(url, headers=self._headers(), json=payload)

    def list_tasks(self, status=None, date_from=None, date_to=None, page=None):
        url = f"{self.base_url}/tasks/"
        params = {}
        if status: params["status"] = status
        if date_from: params["date_from"] = date_from
        if date_to: params["date_to"] = date_to
        if page: params["page"] = page
        return requests.get(url, headers=self._headers(), params=params)

    def get_task(self, task_id):
        url = f"{self.base_url}/tasks/{task_id}/"
        return requests.get(url, headers=self._headers())

    def update_task(self, task_id, data):
        url = f"{self.base_url}/tasks/{task_id}/"
        return requests.patch(url, headers=self._headers(), json=data)

    def delete_task(self, task_id):
        url = f"{self.base_url}/tasks/{task_id}/"
        return requests.delete(url, headers=self._headers())


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tasks API GUI (Django + DRF + JWT)")
        self.geometry("1000x760")
        self.client = ApiClient(DEFAULT_BASE)
        self._build_ui()

    def _build_ui(self):
        # Base URL
        frm_top = ttk.Frame(self, padding=6); frm_top.pack(fill="x")
        ttk.Label(frm_top, text="Base URL:").pack(side="left")
        self.ent_base = ttk.Entry(frm_top, width=50)
        self.ent_base.insert(0, DEFAULT_BASE)
        self.ent_base.pack(side="left", padx=5)
        ttk.Button(frm_top, text="Set", command=self.on_set_base).pack(side="left")

        # Auth
        auth = ttk.LabelFrame(self, text="Auth", padding=8); auth.pack(fill="x", padx=6, pady=6)
        ttk.Label(auth, text="Username").grid(row=0, column=0, sticky="w")
        self.ent_user = ttk.Entry(auth, width=24); self.ent_user.grid(row=0, column=1, padx=4)
        ttk.Label(auth, text="Password").grid(row=0, column=2, sticky="w")
        self.ent_pass = ttk.Entry(auth, show="*", width=24); self.ent_pass.grid(row=0, column=3, padx=4)
        ttk.Button(auth, text="Register", command=self.wrap(self.on_register)).grid(row=0, column=4, padx=2)
        ttk.Button(auth, text="Login",    command=self.wrap(self.on_login)).grid(row=0, column=5, padx=2)
        ttk.Button(auth, text="Refresh",  command=self.wrap(self.on_refresh)).grid(row=0, column=6, padx=2)
        ttk.Button(auth, text="Logout",   command=self.wrap(self.on_logout)).grid(row=0, column=7, padx=2)
        ttk.Label(auth, text="Access").grid(row=1, column=0, sticky="w")
        self.ent_access = ttk.Entry(auth, width=70); self.ent_access.grid(row=1, column=1, columnspan=5, sticky="we", padx=4)
        ttk.Label(auth, text="Refresh").grid(row=2, column=0, sticky="w")
        self.ent_refresh = ttk.Entry(auth, width=70); self.ent_refresh.grid(row=2, column=1, columnspan=5, sticky="we", padx=4)
        for i in range(8): auth.grid_columnconfigure(i, weight=1)

        # Task create + filters
        tasks = ttk.LabelFrame(self, text="Tasks", padding=8); tasks.pack(fill="x", padx=6, pady=6)
        ttk.Label(tasks, text="Title").grid(row=0, column=0, sticky="w")
        self.ent_title = ttk.Entry(tasks, width=30); self.ent_title.grid(row=0, column=1, padx=4)
        ttk.Label(tasks, text="Description").grid(row=0, column=2, sticky="w")
        self.ent_desc = ttk.Entry(tasks, width=30); self.ent_desc.grid(row=0, column=3, padx=4)
        ttk.Label(tasks, text="Due date (YYYY-MM-DD)").grid(row=0, column=4, sticky="w")
        self.ent_due = ttk.Entry(tasks, width=18); self.ent_due.grid(row=0, column=5, padx=4)
        ttk.Label(tasks, text="Status").grid(row=0, column=6, sticky="w")
        self.cmb_status = ttk.Combobox(tasks, values=["pending", "done", "archived"], width=12)
        self.cmb_status.set("pending"); self.cmb_status.grid(row=0, column=7, padx=4)
        ttk.Button(tasks, text="Create task", command=self.wrap(self.on_create)).grid(row=0, column=8, padx=2)
        ttk.Separator(tasks, orient="horizontal").grid(row=1, column=0, columnspan=9, sticky="we", pady=6)

        ttk.Label(tasks, text="List filters: status, date_from, date_to, page").grid(row=2, column=0, columnspan=2, sticky="w")
        self.ent_list_status = ttk.Entry(tasks, width=12); self.ent_list_status.grid(row=2, column=2, padx=4)
        self.ent_list_from   = ttk.Entry(tasks, width=12); self.ent_list_from.grid(row=2, column=3, padx=4)
        self.ent_list_to     = ttk.Entry(tasks, width=12); self.ent_list_to.grid(row=2, column=4, padx=4)
        self.ent_list_page   = ttk.Entry(tasks, width=6);  self.ent_list_page.grid(row=2, column=5, padx=4)
        ttk.Button(tasks, text="List tasks", command=self.wrap(self.on_list)).grid(row=2, column=6, padx=2)

        ttk.Separator(tasks, orient="horizontal").grid(row=3, column=0, columnspan=9, sticky="we", pady=6)

        ttk.Label(tasks, text="Task ID").grid(row=4, column=0, sticky="w")
        self.ent_task_id = ttk.Entry(tasks, width=15); self.ent_task_id.grid(row=4, column=1, padx=4)
        ttk.Button(tasks, text="Get task",    command=self.wrap(self.on_get)).grid(row=4, column=2, padx=2)
        ttk.Label(tasks, text="Update (JSON)").grid(row=4, column=3, sticky="w")
        self.ent_update_json = ttk.Entry(tasks, width=40)
        self.ent_update_json.insert(0, '{"status":"done"}')
        self.ent_update_json.grid(row=4, column=4, columnspan=3, padx=4, sticky="we")
        ttk.Button(tasks, text="Update task", command=self.wrap(self.on_update)).grid(row=4, column=7, padx=2)
        ttk.Button(tasks, text="Delete task", command=self.wrap(self.on_delete)).grid(row=4, column=8, padx=2)
        for i in range(9): tasks.grid_columnconfigure(i, weight=1)

        # List (Treeview)
        list_frame = ttk.LabelFrame(self, text="Tasks list", padding=6); list_frame.pack(fill="both", expand=False, padx=6, pady=(0,6))
        cols = ("id", "title", "status", "due_date", "created_at")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=12)
        self.tree.heading("id", text="ID"); self.tree.column("id", width=60, anchor="center")
        self.tree.heading("title", text="Title"); self.tree.column("title", width=280)
        self.tree.heading("status", text="Status"); self.tree.column("status", width=100, anchor="center")
        self.tree.heading("due_date", text="Due date"); self.tree.column("due_date", width=120, anchor="center")
        self.tree.heading("created_at", text="Created at"); self.tree.column("created_at", width=180, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set); scrollbar.pack(side="right", fill="y")

        # Row actions
        btns = ttk.Frame(self); btns.pack(fill="x", padx=6, pady=(0,6))
        ttk.Button(btns, text="Get selected",    command=self.wrap(self.on_get_selected)).pack(side="left")
        ttk.Button(btns, text="Mark done",       command=self.wrap(self.on_mark_done_selected)).pack(side="left", padx=6)
        ttk.Button(btns, text="Delete selected", command=self.wrap(self.on_delete_selected)).pack(side="left")

        # Double click -> set ID field
        self.tree.bind("<Double-1>", self._on_double_click_row)

        # Context menu
        self.menu = tk.Menu(self, tearoff=0)
        self.menu.add_command(label="Get", command=self.wrap(self.on_get_selected))
        self.menu.add_command(label="Mark done", command=self.wrap(self.on_mark_done_selected))
        self.menu.add_command(label="Delete", command=self.wrap(self.on_delete_selected))
        self.tree.bind("<Button-3>", self._show_context_menu)

        # Output
        out_frame = ttk.LabelFrame(self, text="Output", padding=6); out_frame.pack(fill="both", expand=True, padx=6, pady=6)
        self.txt = ScrolledText(out_frame, wrap="word"); self.txt.pack(fill="both", expand=True)

    # ---------------- Helpers ----------------
    def wrap(self, fn):
        def run():
            try:
                fn()
            except Exception as e:
                self.log(f"ERROR: {e}")
        return lambda: threading.Thread(target=run, daemon=True).start()

    def log(self, text):
        self.txt.insert(tk.END, str(text) + "\n")
        self.txt.see(tk.END)

    def pretty(self, res, title):
        try:
            body = res.json()
        except Exception:
            body = res.text
        self.log(f"== {title} ==")
        self.log(f"Status: {res.status_code}")
        self.log(json.dumps(body, ensure_ascii=False, indent=2) if isinstance(body, (dict, list)) else body)
        self.log("")

    def _update_tree_safe(self, items):
        # Must be called from main thread
        self.tree.delete(*self.tree.get_children())
        for it in items:
            self.tree.insert("", "end", values=(it.get("id"), it.get("title"), it.get("status"),
                                                it.get("due_date"), it.get("created_at")))
    def _populate_tree_from_response(self, res_json):
        # Res of DRF list has {count, next, previous, results}
        items = res_json.get("results") if isinstance(res_json, dict) and "results" in res_json else res_json
        if not isinstance(items, list):
            items = []
        self.after(0, self._update_tree_safe, items)

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select row", "Выберите задачу в списке.")
            return None
        vals = self.tree.item(sel[0], "values")
        return vals[0] if vals else None

    def _on_double_click_row(self, _event):
        tid = self._selected_id()
        if tid:
            self.ent_task_id.delete(0, tk.END)
            self.ent_task_id.insert(0, tid)

    def _show_context_menu(self, event):
        try:
            self.tree.selection_set(self.tree.identify_row(event.y))
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    # ---------------- Actions ----------------
    def on_set_base(self):
        self.client.base_url = self.ent_base.get().strip().rstrip("/")
        self.log(f"Base URL set to: {self.client.base_url}")

    def on_register(self):
        res = self.client.register(self.ent_user.get().strip(), self.ent_pass.get().strip())
        self.pretty(res, "Register")

    def on_login(self):
        res = self.client.login(self.ent_user.get().strip(), self.ent_pass.get().strip())
        self.pretty(res, "Login")
        if res.ok:
            self.ent_access.delete(0, tk.END); self.ent_access.insert(0, self.client.access or "")
            self.ent_refresh.delete(0, tk.END); self.ent_refresh.insert(0, self.client.refresh or "")

    def on_refresh(self):
        if not self.ent_refresh.get().strip() and not self.client.refresh:
            messagebox.showinfo("Refresh", "Нет refresh токена.")
            return
        self.client.refresh = self.ent_refresh.get().strip() or self.client.refresh
        res = self.client.refresh_token()
        self.pretty(res, "Refresh token")
        if res.ok:
            self.ent_access.delete(0, tk.END); self.ent_access.insert(0, self.client.access or "")

    def on_logout(self):
        self.client.access = self.ent_access.get().strip() or self.client.access
        self.client.refresh = self.ent_refresh.get().strip() or self.client.refresh
        res = self.client.logout()
        self.pretty(res, "Logout")

    def on_create(self):
        res = self.client.create_task(
            self.ent_title.get().strip(),
            self.ent_desc.get().strip(),
            self.ent_due.get().strip() or None,
            self.cmb_status.get().strip() or "pending",
        )
        self.pretty(res, "Create task")
        # refresh list on success
        if res.ok: self.on_list()

    def on_list(self):
        res = self.client.list_tasks(
            self.ent_list_status.get().strip() or None,
            self.ent_list_from.get().strip() or None,
            self.ent_list_to.get().strip() or None,
            self.ent_list_page.get().strip() or None,
        )
        self.pretty(res, "List tasks")
        try:
            data = res.json()
        except Exception:
            data = []
        self._populate_tree_from_response(data)

    def on_get(self):
        tid = self.ent_task_id.get().strip()
        if not tid:
            messagebox.showinfo("Task ID", "Введите Task ID.")
            return
        res = self.client.get_task(tid)
        self.pretty(res, "Get task")

    def on_update(self):
        tid = self.ent_task_id.get().strip()
        if not tid:
            messagebox.showinfo("Task ID", "Введите Task ID.")
            return
        try:
            payload = json.loads(self.ent_update_json.get().strip())
        except json.JSONDecodeError:
            messagebox.showerror("Invalid JSON", "Update JSON is invalid.")
            return
        res = self.client.update_task(tid, payload)
        self.pretty(res, "Update task")
        if res.ok: self.on_list()

    def on_delete(self):
        tid = self.ent_task_id.get().strip()
        if not tid:
            messagebox.showinfo("Task ID", "Введите Task ID.")
            return
        if not messagebox.askyesno("Delete", f"Удалить задачу #{tid}?"):
            return
        res = self.client.delete_task(tid)
        self.pretty(res, "Delete task")
        if res.status_code in (200, 204): self.on_list()

    # Row actions
    def on_get_selected(self):
        tid = self._selected_id()
        if tid:
            self.ent_task_id.delete(0, tk.END); self.ent_task_id.insert(0, tid)
            self.on_get()

    def on_mark_done_selected(self):
        tid = self._selected_id()
        if tid:
            res = self.client.update_task(tid, {"status": "done"})
            self.pretty(res, "Mark done (selected)")
            if res.ok: self.on_list()

    def on_delete_selected(self):
        tid = self._selected_id()
        if tid and messagebox.askyesno("Delete", f"Удалить задачу #{tid}?"):
            res = self.client.delete_task(tid)
            self.pretty(res, "Delete (selected)")
            if res.status_code in (200, 204): self.on_list()


if __name__ == "__main__":
    try:
        App().mainloop()
    except Exception as e:
        print("Failed to start GUI:", e)
