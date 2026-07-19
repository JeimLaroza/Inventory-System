import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import datetime
from db import get_connection
import csv
from admin_log import log_admin_action
from tree_refresh import sync_treeview

def send_notification(user_id, message):
    conn = get_connection()
    if not conn:
        return
    #Coder: Jeim Stoffel V. Larozas
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO notifications (user_id, message)
            VALUES (%s, %s)
        """, (user_id, message))
        conn.commit()
        cur.close()
    except:
        pass
    finally:
        conn.close()


def auto_expire_reservations():
    """Mark old pending/reserved reservations as expired automatically."""
    import datetime
    conn = get_connection()
    cur = conn.cursor()
    today = datetime.date.today()
    try:
        cur.execute("""
            UPDATE transactions
            SET status = 'expired', updated_at = NOW()
            WHERE type = 'reserve'
              AND status IN ('pending', 'reserved')
              AND reserve_date < %s
        """, (today,))
        conn.commit()
    except Exception as e:
        print(f"[Auto-Expire] Error: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()

def open_admin_transactions(root, admin=None):
    win = tk.Toplevel(root)
    win.title("Transactions")
    win.attributes("-fullscreen", True)
    primary = "#800000"
    accent = "#0b4bff"
    bg = "#f7e8f5"
    panel = "#fff7ff"
    text = "#1f1722"
    muted = "#6f6474"
    win.configure(bg=bg)

    tx_style = ttk.Style(win)
    tx_style.theme_use("default")
    tx_style.configure("TNotebook", background=bg, borderwidth=0)
    tx_style.configure("TNotebook.Tab", background="#fff1fb", foreground=text, padding=(18, 10), font=("Arial", 11, "bold"))
    tx_style.map("TNotebook.Tab", background=[("selected", "#d9c7ff")], foreground=[("selected", accent)])
    tx_style.layout("TNotebook.Tab", [])
    tx_style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=text, rowheight=32, font=("Arial", 10), borderwidth=0)
    tx_style.configure("Treeview.Heading", background="#f4dcff", foreground=text, font=("Arial", 10, "bold"), relief="flat")
    tx_style.map("Treeview", background=[("selected", "#d9c7ff")], foreground=[("selected", text)])

    shell = tk.Frame(win, bg=bg)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg="#fff1fb", width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg="#fff1fb")
    brand.pack(fill="x", pady=(28, 24), padx=22)
    tk.Label(brand, text="INVENTORY", bg="#fff1fb", fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg="#fff1fb", fg=accent, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="Transactions", bg="#fff1fb", fg=accent, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(8, 18))

    content = tk.Frame(shell, bg=bg)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=bg, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text="Transactions", font=("Arial", 24, "bold"), bg=bg, fg=text, anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="Admin Workflow", bg="#ffffff", fg=text, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    notebook = ttk.Notebook(content)
    notebook.pack(fill="both", expand=True, padx=24, pady=(0, 24))

    nav_buttons = []
    nav_style = {
        "font": ("Arial", 15, "bold"),
        "width": 20,
        "height": 2,
        "relief": "flat",
        "bd": 0,
        "anchor": "w",
        "padx": 24,
        "activebackground": "#ead7ef",
        "activeforeground": accent,
    }

    def set_nav_active(index):
        for button in nav_buttons:
            button.configure(bg="#fff1fb", fg=text)
        if 0 <= index < len(nav_buttons):
            nav_buttons[index].configure(bg="#d9c7ff", fg=accent)

    def add_nav(label, index):
        button = tk.Button(sidebar, text=label, bg="#fff1fb", fg=text, command=lambda: [notebook.select(index), set_nav_active(index)], **nav_style)
        button.pack(fill="x", padx=20, pady=6)
        nav_buttons.append(button)

    for idx, label in enumerate(("Requests", "For Release", "For Return", "History", "Admin Logs")):
        add_nav(label, idx)
    set_nav_active(0)

    footer = tk.Frame(sidebar, bg="#fff1fb")
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Back to Dashboard", bg=primary, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=win.destroy).pack(fill="x")
    # Tabs
    requests_frame = tk.Frame(notebook, bg=bg)
    for_release_frame = tk.Frame(notebook, bg=bg)
    for_return_frame = tk.Frame(notebook, bg=bg)
    history_frame = tk.Frame(notebook, bg=bg)
    admin_log_frame = tk.Frame(notebook, bg=bg)

    notebook.add(requests_frame, text="Requests")
    notebook.add(for_release_frame, text="For Release")
    notebook.add(for_return_frame, text="For Return")
    notebook.add(history_frame, text="History")
    notebook.add(admin_log_frame, text="Admin Logs")

    

def open_admin_transactions(root, admin=None):
    win = tk.Toplevel(root)
    win.title("Transactions")
    win.attributes("-fullscreen", True)
    primary = "#800000"
    accent = "#0b4bff"
    bg = "#f7e8f5"
    panel = "#fff7ff"
    text = "#1f1722"
    muted = "#6f6474"
    win.configure(bg=bg)

    tx_style = ttk.Style(win)
    tx_style.theme_use("default")
    tx_style.configure("TNotebook", background=bg, borderwidth=0)
    tx_style.configure("TNotebook.Tab", background="#fff1fb", foreground=text, padding=(18, 10), font=("Arial", 11, "bold"))
    tx_style.map("TNotebook.Tab", background=[("selected", "#d9c7ff")], foreground=[("selected", accent)])
    tx_style.layout("TNotebook.Tab", [])
    tx_style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=text, rowheight=32, font=("Arial", 10), borderwidth=0)
    tx_style.configure("Treeview.Heading", background="#f4dcff", foreground=text, font=("Arial", 10, "bold"), relief="flat")
    tx_style.map("Treeview", background=[("selected", "#d9c7ff")], foreground=[("selected", text)])

    shell = tk.Frame(win, bg=bg)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg="#fff1fb", width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg="#fff1fb")
    brand.pack(fill="x", pady=(28, 24), padx=22)
    tk.Label(brand, text="INVENTORY", bg="#fff1fb", fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg="#fff1fb", fg=accent, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="Transactions", bg="#fff1fb", fg=accent, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(8, 18))

    content = tk.Frame(shell, bg=bg)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=bg, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text="Transactions", font=("Arial", 24, "bold"), bg=bg, fg=text, anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="Admin Workflow", bg="#ffffff", fg=text, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    notebook = ttk.Notebook(content)
    notebook.pack(fill="both", expand=True, padx=24, pady=(0, 24))

    nav_buttons = []
    nav_style = {
        "font": ("Arial", 15, "bold"),
        "width": 20,
        "height": 2,
        "relief": "flat",
        "bd": 0,
        "anchor": "w",
        "padx": 24,
        "activebackground": "#ead7ef",
        "activeforeground": accent,
    }

    def set_nav_active(index):
        for button in nav_buttons:
            button.configure(bg="#fff1fb", fg=text)
        if 0 <= index < len(nav_buttons):
            nav_buttons[index].configure(bg="#d9c7ff", fg=accent)

    def add_nav(label, index):
        button = tk.Button(sidebar, text=label, bg="#fff1fb", fg=text, command=lambda: [notebook.select(index), set_nav_active(index)], **nav_style)
        button.pack(fill="x", padx=20, pady=6)
        nav_buttons.append(button)

    for idx, label in enumerate(("Requests", "For Release", "For Return", "History", "Admin Logs")):
        add_nav(label, idx)
    set_nav_active(0)

    footer = tk.Frame(sidebar, bg="#fff1fb")
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Back to Dashboard", bg=primary, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=win.destroy).pack(fill="x")

    def apply_transaction_theme(container):
        for child in container.winfo_children():
            cls = child.winfo_class()
            try:
                if cls in ("Frame", "Labelframe"):
                    child.configure(bg=bg)
                elif cls == "Label":
                    child.configure(bg=bg, fg=text)
                elif cls == "Button":
                    child.configure(bg=primary, fg="white", activebackground="#510400", activeforeground="white", relief="flat", bd=0)
                elif cls == "Entry":
                    child.configure(bg="#ffffff", fg=text, relief="flat", highlightbackground="#d8b9e4", highlightthickness=1)
            except tk.TclError:
                pass
            apply_transaction_theme(child)
    # Tabs
    requests_frame = tk.Frame(notebook, bg=bg)
    for_release_frame = tk.Frame(notebook, bg=bg)
    for_return_frame = tk.Frame(notebook, bg=bg)
    history_frame = tk.Frame(notebook, bg=bg)
    admin_log_frame = tk.Frame(notebook, bg=bg)

    notebook.add(requests_frame, text="Requests")
    notebook.add(for_release_frame, text="For Release")
    notebook.add(for_return_frame, text="For Return")
    notebook.add(history_frame, text="History")
    notebook.add(admin_log_frame, text="Admin Logs")

    # =======================================================
    #                    ADMIN LOGS TAB
    # =======================================================
    def load_admin_logs_ui():
        # Import inside the function to avoid circular references
        from db import get_connection
        import csv
        from tkinter import filedialog

        # Clear existing widgets
        for widget in admin_log_frame.winfo_children():
            widget.destroy()

        # =============================
        #  TITLE (Centered Header)
        # =============================
        title_frame = tk.Frame(admin_log_frame, bg="#ecf0f1")
        title_frame.pack(fill="x", pady=(15, 5))

        tk.Label(
            title_frame,
            text="🧾 Admin Activity Logs",
            font=("Arial", 24, "bold"),
            bg="#ecf0f1",
            fg="#000000"
        ).pack(anchor="center")

        # =============================
        #  SEARCH / CONTROL BAR
        # =============================
        search_frame = tk.Frame(admin_log_frame, bg="#ecf0f1")
        search_frame.pack(fill="x", pady=10)

        # Search field and controls
        tk.Label(search_frame, text="Search:", font=("Arial", 14), bg="#ecf0f1").pack(side="left", padx=(20, 5))
        search_var = tk.StringVar()
        tk.Entry(search_frame, textvariable=search_var, font=("Arial", 14), width=35).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="🔍 Search", bg="#800000", fg="white",
            font=("Arial", 12, "bold"),
            command=lambda: load_logs(search_var.get().strip())
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="🔄 Reset", bg="#800000", fg="white",
            font=("Arial", 12, "bold"),
            command=lambda: load_logs("")
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="📤 Export CSV", bg="#800000", fg="white",
            font=("Arial", 12, "bold"),
            command=lambda: export_to_csv()
        ).pack(side="left", padx=5)


        # =============================
        #  TABLE VIEW
        # =============================
        cols = ("Admin", "Action", "Item", "User", "Timestamp")
        tree = ttk.Treeview(admin_log_frame, columns=cols, show="headings", height=20)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=220, anchor="center")
        tree.pack(fill="both", expand=True, padx=20, pady=10)

        # =============================
        #  FUNCTIONS
        # =============================
        def load_logs(search_text=""):
            for row in tree.get_children():
                tree.delete(row)

            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM admin_logs ORDER BY timestamp DESC")
            rows = cur.fetchall()
            cur.close()
            conn.close()

            st = search_text.lower().strip()
            for r in rows:
                if not st or any(st in str(v).lower() for v in r.values()):
                    tree.insert(
                        "",
                        "end",
                        values=(r["admin_name"], r["action"], r["item_name"], r["user_name"], r["timestamp"])
                    )

        def export_to_csv():
            admin_log_frame.grab_release()
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV Files", "*.csv")],
                title="Save Admin Logs As"
            )
            admin_log_frame.grab_set()
            if not file_path:
                return
            rows = [tree.item(i)["values"] for i in tree.get_children()]
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(cols)
                writer.writerows(rows)
            messagebox.showinfo("Export Successful", f"Logs saved to:\n{file_path}")
        # Initial Load
        load_logs()
        apply_transaction_theme(admin_log_frame)

    def on_tab_change(event):
        current_tab = notebook.tab(notebook.select(), "text")
        try:
            set_nav_active(notebook.index(notebook.select()))
        except tk.TclError:
            pass
        if current_tab == "Admin Logs":
            # Start refreshing when Admin Logs tab is active
            load_admin_logs_ui()

    notebook.bind("<<NotebookTabChanged>>", on_tab_change)


    load_admin_logs_ui()
    win.after(250, lambda: apply_transaction_theme(notebook))

    # =========================================================
    # ---------------- REQUESTS TAB --------------------------- #
    # =========================================================
    search_frame = tk.Frame(requests_frame, bg="#ecf0f1")
    search_frame.pack(fill="x", pady=10)

    tk.Label(search_frame, text="", font=("Arial", 14), bg="#ecf0f1").pack(side="left", padx=5)
    req_search_var = tk.StringVar()
    tk.Entry(search_frame, textvariable=req_search_var, font=("Arial", 14), width=40).pack(side="left", padx=5)
    tk.Button(search_frame, text="🔍 Search", bg="#800000", fg="white", font=("Arial", 12, "bold"),
              command=lambda: load_requests(req_search_var.get().strip())).pack(side="left", padx=5)
    tk.Button(search_frame, text="🔄 Reset", bg="#800000", fg="white", font=("Arial", 12, "bold"),
              command=lambda: load_requests()).pack(side="left", padx=5)
    tk.Label(requests_frame, text="Users with Pending Requests",
             font=("Arial", 20, "bold"), bg="#ecf0f1", fg="#000000").pack(pady=10)

    req_cols = ("name", "role", "pending_count", "latest_request")
    req_tree = ttk.Treeview(requests_frame, columns=req_cols, show="headings", height=20)
    for col in req_cols:
        req_tree.heading(col, text=col.replace("_", " ").title())
        req_tree.column(col, width=250, anchor="center")
    req_tree.pack(fill="both", expand=True, padx=20, pady=10)

    def load_requests(search_text=""):
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT u.id AS user_id, u.name, u.role,
                   COUNT(t.id) AS pending_count,
                   MAX(t.created_at) AS latest_request
            FROM transactions t
            JOIN users u ON t.user_id = u.id
            WHERE t.status = 'pending'
            GROUP BY u.id, u.name, u.role
            ORDER BY latest_request DESC
        """)
        rows = []
        item_ids = []
        for r in cur.fetchall():
            if search_text.lower() in r["name"].lower() or not search_text:
                item_ids.append(r["user_id"])
                rows.append((r["name"], r["role"], r["pending_count"], r["latest_request"]))
        cur.close()
        conn.close()
        sync_treeview(req_tree, rows, item_ids=item_ids)

    def show_user_requests(user_id, name, role):
        popup = tk.Toplevel(win)
        popup.title(f"{name}'s Requests")
        popup.attributes("-fullscreen", True)
        popup.configure(bg="#f7e8f5")

        header = tk.Frame(popup, bg="#fff1fb", height=92)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text=f"📦 Requests of {name} ({role.title()})",
                font=("Arial", 26, "bold"), bg="#fff1fb", fg="#1f1722", pady=15).pack(side="left", padx=24, fill="y")
        tk.Button(header, text="⬅ Back", bg="#800000", fg="white",
                font=("Arial", 14, "bold"), command=popup.destroy).pack(side="right", padx=15)

        bottom = tk.Frame(popup, bg="#fff1fb", height=86)
        bottom.pack(side="bottom", fill="x")
        bottom.pack_propagate(False)

        columns = ("item_id", "item_name", "category", "quantity", "type", "created_at")
        tree = ttk.Treeview(popup, columns=columns, show="headings", height=25)
        for col in columns:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=200, anchor="center")
        tree.pack(fill="both", expand=True, pady=10)

        conn = get_connection()
        # Cursor 1 → Grouped consumables
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT 
                t.id AS trans_id,
                i.id AS item_id,
                i.name AS item_name,
                i.category,
                SUM(t.quantity) AS quantity,
                t.type,
                MIN(t.created_at) AS created_at
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s AND t.status='pending' AND i.category='Consumables'
            GROUP BY i.id, i.name, i.category, t.type
            ORDER BY created_at DESC
        """, (user_id,))
        grouped_consumables = cur.fetchall()
        cur.close()

        # Cursor 2 → Individual networking and electronics
        cur2 = conn.cursor(dictionary=True)
        cur2.execute("""
            SELECT 
                t.id AS trans_id,
                i.id AS item_id,
                i.name AS item_name,
                i.category,
                t.quantity,
                t.type,
                t.created_at
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s AND t.status='pending' AND i.category != 'Consumables'
            ORDER BY t.created_at DESC
        """, (user_id,))
        individual_items = cur2.fetchall()
        cur2.close()
        conn.close()

        # Combine both results
        rows = grouped_consumables + individual_items

        # Insert rows into the table
        display_rows = []
        item_ids = []
        for r in rows:
            tree.insert("", "end", iid=str(r["trans_id"]),
                        values=(r["item_id"], r["item_name"], r["category"],
                                r["quantity"], r["type"], r["created_at"]))

        # ============================================================
        # ---------------- APPROVE / REJECT FUNCTION ----------------
        # ============================================================
        def approve_or_reject(action): 
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select at least one item.")
                return

            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            try:
                for sel in selected:
                    trans_id = sel  # Treeview iid stores the transaction ID
                    cur.execute("SELECT item_id, user_id, type FROM transactions WHERE id=%s", (trans_id,))
                    result = cur.fetchone()

                    if not result:
                        messagebox.showwarning("Not Found", f"No transaction found for ID {trans_id}.")
                        continue

                    item_id = result["item_id"]
                    user_id = result["user_id"]
                    req_type = result["type"]

                    # Determine new status
                    if action == "approved":
                        new_status = "return_approved" if req_type == "return" else "approved"
                    else:
                        new_status = "return_rejected" if req_type == "return" else "rejected"

                    # Get item info
                    cur.execute("SELECT name, category, stock FROM items WHERE id=%s", (item_id,))
                    item = cur.fetchone()
                    item_name = item["name"] if item else "Unknown"

                    if item:
                        category = item["category"].lower()

                        # ------------------------------
                        # FIX: CONSUMABLES ARE GROUPED
                        # ------------------------------
                        if category == "consumables":
                            cur.execute("""
                                UPDATE transactions
                                SET status=%s
                                WHERE user_id=%s AND item_id=%s AND status='pending'
                            """, (new_status, user_id, item_id))

                        else:
                            # Non-consumables → handle ONLY selected transaction
                            cur.execute("UPDATE transactions SET status=%s WHERE id=%s", (new_status, trans_id))

                        # ------------------------------
                        # FIX: BORROW ≠ RESERVE LOGIC
                        # ------------------------------
                        if action == "approved":

                            # ⭐ BORROW notifications
                            if req_type == "borrow":
                                # No stock deduction here
                                send_notification(
                                    user_id,
                                    f"Your borrow request for '{item_name}' has been approved."
                                )

                            # ⭐ RESERVE notifications
                            elif req_type == "reserve":
                                send_notification(
                                    user_id,
                                    f"Your reservation request for '{item_name}' has been approved and is ready for release."
                                )

                            # ⭐ RETURN notifications
                            elif req_type == "return":
                                send_notification(
                                    user_id,
                                    f"Your return request for '{item_name}' has been approved. Please return the item to the admin."
                                )

                        else:
                            # ⭐ REJECTION notifications
                            if req_type == "borrow":
                                send_notification(
                                    user_id,
                                    f"Your borrow request for '{item_name}' has been rejected."
                                )
                            elif req_type == "reserve":
                                send_notification(
                                    user_id,
                                    f"Your reservation request for '{item_name}' has been rejected."
                                )
                            elif req_type == "return":
                                cur.execute("""
                                    UPDATE transactions
                                    SET status='released', updated_at=NOW()
                                    WHERE user_id=%s
                                      AND item_id=%s
                                      AND type IN ('borrow', 'reserve')
                                      AND status='return_pending'
                                    ORDER BY updated_at DESC
                                    LIMIT 1
                                """, (user_id, item_id))
                                send_notification(
                                    user_id,
                                    f"Your return request for '{item_name}' has been rejected."
                                )

                conn.commit()
                messagebox.showinfo("Success", f"Items successfully {action}!", parent=popup)

                # Log admin action
                log_admin_action(
                    admin_name="Admin",
                    action=f"{action.title()} {req_type} request",
                    item_name=result.get("item_name", "Unknown") if 'item_name' in result else None,
                    user_name=name if 'name' in locals() else None
                )

                refresh_user_table()

            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to {action}: {e}", parent=popup)
            finally:
                cur.close()
                conn.close()


        # ============================================================
        # ---------------- REFRESH FUNCTION --------------------------
        # ============================================================
        def refresh_user_table():
            # Remove all rows from current view
            for row in tree.get_children():
                tree.delete(row)

            conn2 = get_connection()

            # Cursor 1 → Grouped consumables
            cur2 = conn2.cursor(dictionary=True)
            cur2.execute("""
                SELECT 
                    t.id AS trans_id,
                    i.id AS item_id,
                    i.name AS item_name,
                    i.category,
                    SUM(t.quantity) AS quantity,
                    t.type,
                    MIN(t.created_at) AS created_at
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                WHERE t.user_id=%s AND t.status='pending' AND i.category='Consumables'
                GROUP BY i.id, i.name, i.category, t.type
                ORDER BY created_at DESC
            """, (user_id,))
            grouped_consumables = cur2.fetchall()
            cur2.close()

            # Cursor 2 → Individual Networking and Electronics
            cur3 = conn2.cursor(dictionary=True)
            cur3.execute("""
                SELECT 
                    t.id AS trans_id,
                    i.id AS item_id,
                    i.name AS item_name,
                    i.category,
                    t.quantity,
                    t.type,
                    t.created_at
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                WHERE t.user_id=%s AND t.status='pending' AND i.category != 'Consumables'
                ORDER BY t.created_at DESC
            """, (user_id,))
            individual_items = cur3.fetchall()
            cur3.close()
            conn2.close()

            rows = grouped_consumables + individual_items

            for r in rows:
                tree.insert("", "end", iid=str(r["trans_id"]),
                            values=(r["item_id"], r["item_name"], r["category"],
                                    r["quantity"], r["type"], r["created_at"]))

            # Also refresh admin lists silently
            win.after(150, lambda: (load_requests(), load_for_release(), load_for_return(), load_history()))

                # ✅ Schedule the refresh right after the popup closes
            popup.after(100, refresh_user_table)

        tk.Frame(bottom, bg="#fff1fb").pack(side="left", fill="x", expand=True)

        tk.Button(bottom, text="✅ Approve Selected", bg="#800000", fg="white",
                  font=("Arial", 16, "bold"), width=20,
                  command=lambda: approve_or_reject("approved")).pack(side="left", padx=60)
        tk.Button(bottom, text="❌ Reject Selected", bg="#800000", fg="white",
                  font=("Arial", 16, "bold"), width=20,
                  command=lambda: approve_or_reject("rejected")).pack(side="left", padx=60)
        tk.Frame(bottom, bg="#fff1fb").pack(side="left", fill="x", expand=True)

    def on_request_click(event):
        item_id = req_tree.identify_row(event.y)
        if not item_id:
            return
        values = req_tree.item(item_id, "values")
        if values:
            # we stored user id in iid already; use it instead of querying by name
            try:
                user_id = int(item_id)
            except ValueError:
                conn = get_connection()
                cur = conn.cursor(dictionary=True)
                cur.execute("SELECT id FROM users WHERE name=%s", (values[0],))
                user = cur.fetchone()
                cur.close()
                conn.close()
                if user:
                    user_id = user["id"]
                else:
                    return
            name, role = values[0], values[1]
            show_user_requests(user_id, name, role)

    req_tree.bind("<Double-1>", on_request_click)

    def auto_refresh_requests():
        """Automatically refresh the Requests table every 5 seconds."""
        load_requests()
        win.after(5000, auto_refresh_requests)
    auto_refresh_requests()


    # =========================================================
    # ---------------- FOR RELEASE TAB ------------------------ #
    # =========================================================
    release_search_frame = tk.Frame(for_release_frame, bg="#ecf0f1")
    release_search_frame.pack(fill="x", pady=10)

    release_search_var = tk.StringVar()
    tk.Entry(release_search_frame, textvariable=release_search_var, font=("Arial", 14), width=40).pack(side="left", padx=5)
    tk.Button(release_search_frame, text="🔍 Search", bg="#800000", fg="white", font=("Arial", 12, "bold"),
              command=lambda: load_for_release(release_search_var.get().strip())).pack(side="left", padx=5)
    tk.Button(release_search_frame, text="🔄 Reset", bg="#800000", fg="white", font=("Arial", 12, "bold"),
              command=lambda: load_for_release()).pack(side="left", padx=5)
    tk.Label(for_release_frame, text="Users with Approved (Pending Release) Items",
             font=("Arial", 20, "bold"), bg="#ecf0f1", fg="#000000").pack(pady=10)

    release_cols = ("name", "role", "approved_count", "latest_approval")
    release_tree = ttk.Treeview(for_release_frame, columns=release_cols, show="headings", height=20)
    for col in release_cols:
        release_tree.heading(col, text=col.replace("_", " ").title())
        release_tree.column(col, width=250, anchor="center")
    release_tree.pack(fill="both", expand=True, padx=20, pady=10)

    def load_for_release(search_text=""):
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            # ✅ Show only approved (not yet released) transactions
            cur.execute("""
                SELECT u.id AS user_id, u.name, u.role,
                       COUNT(t.id) AS approved_count,
                       MAX(t.created_at) AS latest_approval
                FROM transactions t
                JOIN users u ON t.user_id = u.id
                WHERE t.status = 'approved'
                GROUP BY u.id, u.name, u.role
                ORDER BY latest_approval DESC
            """)
            rows = cur.fetchall()

            display_rows = []
            item_ids = []
            for r in rows:
                if search_text.lower() in r["name"].lower() or \
                search_text.lower() in r["role"].lower() or \
                search_text == "":
                    item_ids.append(r["user_id"])
                    display_rows.append((r["name"], r["role"], r["approved_count"], r["latest_approval"]))
            sync_treeview(release_tree, display_rows, item_ids=item_ids)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load release list: {e}")
        finally:
            cur.close()
            conn.close()


    def auto_refresh_release():
        load_for_release(release_search_var.get().strip())
        win.after(5000, auto_refresh_release)
    auto_refresh_release()

    def show_user_for_release(user_id, name, role):
        popup = tk.Toplevel(win)
        popup.title(f"{name}'s Pending Releases")
        popup.attributes("-fullscreen", True)
        popup.configure(bg="#f7e8f5")

        header = tk.Frame(popup, bg="#fff1fb", height=92)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text=f"🔓 Pending Releases of {name} ({role.title()})",
                 font=("Arial", 26, "bold"), bg="#fff1fb", fg="#1f1722", pady=15).pack(side="left", padx=24, fill="y")
        tk.Button(header, text="⬅ Close", bg="#800000", fg="white",
                  font=("Arial", 14, "bold"), command=popup.destroy).pack(side="right", padx=15)

        bottom = tk.Frame(popup, bg="#fff1fb", height=86)
        bottom.pack(side="bottom", fill="x")
        bottom.pack_propagate(False)
        
        filter_frame = tk.Frame(popup, bg="#ecf0f1")
        filter_frame.pack(fill="x", pady=10)
        tk.Label(filter_frame, text="🔍 Search:", bg="#ecf0f1", font=("Arial", 14, "bold")).pack(side="left", padx=10)
        search_var = tk.StringVar()
        search_entry = tk.Entry(filter_frame, textvariable=search_var, font=("Arial", 14), width=30)
        search_entry.pack(side="left", padx=5)
        tk.Button(filter_frame, text="Apply Filter", bg="#800000", fg="white",
                font=("Arial", 12, "bold"), command=lambda: load_filtered(search_var.get().strip())).pack(side="left", padx=5)
        tk.Button(filter_frame, text="Reset", bg="#800000", fg="white",
                font=("Arial", 12, "bold"), command=lambda: load_filtered("")).pack(side="left", padx=5)

        columns = ("item_id", "item_name", "quantity", "type", "status", "created_at")
        tree = ttk.Treeview(popup, columns=columns, show="headings", height=25)
        for col in columns:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=220, anchor="center")
        tree.pack(fill="both", expand=True, pady=10)
        
        def load_filtered(search_text=""):
            for row in tree.get_children():
                tree.delete(row)

            conn = get_connection()
# --- FIX: Group consumables, keep networking/electronics separate ---

            # Cursor 1 → Grouped consumables
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT 
                    t.id AS trans_id,
                    i.id AS item_id,
                    i.name AS item_name,
                    i.category,
                    SUM(t.quantity) AS quantity,
                    t.type,
                    t.status,
                    MIN(t.created_at) AS created_at
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                WHERE t.user_id=%s AND t.status='approved' AND i.category='Consumables'
                GROUP BY i.id, i.name, i.category, t.type
                ORDER BY created_at DESC
            """, (user_id,))
            grouped_consumables = cur.fetchall()
            cur.close()

            # Cursor 2 → Individual networking and electronics
            cur2 = conn.cursor(dictionary=True)
            cur2.execute("""
                SELECT 
                    t.id AS trans_id,
                    i.id AS item_id,
                    i.name AS item_name,
                    i.category,
                    t.quantity,
                    t.type,
                    t.status,
                    t.created_at
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                WHERE t.user_id=%s AND t.status='approved' AND i.category != 'Consumables'
                ORDER BY t.created_at DESC
            """, (user_id,))
            individual_items = cur2.fetchall()
            cur2.close()

            # Combine both sets
            rows = grouped_consumables + individual_items
            conn.close()

            for r in rows:
                if (search_text.lower() in r["item_name"].lower() or
                    search_text.lower() in r["type"].lower() or
                    search_text.lower() in r["status"].lower() or
                    search_text == ""):
                    tree.insert("", "end", iid=str(r["trans_id"]),
                    values=(r["item_id"], r["item_name"], r["quantity"], r["type"], r["status"], r["created_at"]))
        # Initial load
        load_filtered()

        def scan_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select an item first.", parent=popup)
                return

            sel = selected[0]
            trans_id = int(sel)  # ✅ Treeview iid = transaction ID
            values = tree.item(sel, "values")

            item_id = int(values[0])   # First column = item_id
            item_name = values[1]
            quantity = int(values[2])
            type_ = values[3]
            status = values[4]

            if status.lower() != "approved":
                messagebox.showwarning("Invalid", "This item is not ready for release.", parent=popup)
                return

            scan_popup = tk.Toplevel(popup)
            scan_popup.title("Scan RFID to Release")
            scan_popup.geometry("500x400")
            scan_popup.configure(bg="#ecf0f1")
            scan_popup.attributes("-topmost", True)

            tk.Label(scan_popup, text=f"Releasing {quantity} × {item_name}",
                     font=("Arial", 18, "bold"), bg="#ecf0f1").pack(pady=15)
            tk.Label(scan_popup, text="Scan or manually type the RFID code, then press Enter.",
                     font=("Arial", 14), bg="#ecf0f1").pack(pady=10)
            listbox = tk.Listbox(scan_popup, font=("Arial", 12), width=50, height=10)
            listbox.pack(pady=10)
            entry = tk.Entry(scan_popup, font=("Arial", 14), width=34)
            entry.pack(pady=(0, 10), ipady=6)
            entry.focus_set()

            def on_key(event):
                if event.keysym != "Return":
                    return
                tag = entry.get().strip()
                entry.delete(0, tk.END)
                if not tag:
                    return

                conn = get_connection()
                cur = conn.cursor(dictionary=True)
                try:
                    # ✅ Find the item by RFID and ID
                    cur.execute("""
                        SELECT id, name, category, stock, rfid_code, status
                        FROM items
                        WHERE rfid_code = %s
                        AND name = %s
                        AND category = (SELECT category FROM items WHERE id = %s)
                    """, (tag, item_name, item_id))
                    item = cur.fetchone()

                    if not item:
                        messagebox.showerror("Invalid RFID", f"❌ Tag {tag} does not match this item.", parent=scan_popup)
                        return

                    # ✅ Equipment → just mark borrowed
                    if item["category"].lower() != "consumables":
                        if str(item["status"]).lower() not in ("available", "partially_reserved"):
                            messagebox.showerror("Unavailable", f"Tag {tag} is not available for release.", parent=scan_popup)
                            return

                        cur.execute("UPDATE items SET status='borrowed' WHERE id=%s", (item["id"],))
                        cur.execute("""
                            UPDATE transactions
                            SET item_id=%s, status='released', released_at=NOW(), release_time=NOW(), updated_at=NOW()
                            WHERE id=%s
                        """, (item["id"], trans_id))
                        send_notification(
                        user_id,
                        f"Your item '{item_name}' has been released. Please pick it up.")

                        conn.commit()
                        listbox.insert("end", f"✅ Released {quantity} × {item_name} (RFID: {tag})")
                        messagebox.showinfo("Released", f"Released {quantity} × {item_name}.", parent=scan_popup)
                        log_admin_action(
                            admin_name="Admin",
                            action=f"Released {quantity} × '{item_name}' via RFID (Tag: {tag})",
                            item_name=item_name,
                            user_name=name
                        )
                        # ✅ Remove the released item immediately from the current popup list
                        tree.delete(sel)

                        # ✅ Refresh both the popup and main For Release lists
                        popup.after(100, load_filtered)
                        popup.after(150, load_for_release)

                        scan_popup.destroy()
                        return

                    # ✅ Consumables → ONE scan releases ALL grouped quantity
                    if item["category"].lower() == "consumables":
                        new_stock = max(0, item["stock"] - quantity)
                        new_status_item = 'available' if new_stock > 0 else 'unavailable'

                        cur.execute("""
                            UPDATE items
                            SET stock=%s, status=%s
                            WHERE id=%s
                        """, (new_stock, new_status_item, item["id"]))

                        # Release ALL grouped consumable transactions for this user + item
                        cur.execute("""
                            UPDATE transactions
                            SET item_id=%s, status='released', released_at=NOW(), release_time=NOW(), updated_at=NOW()
                            WHERE user_id=%s
                            AND status='approved'
                            AND item_id IN (
                                SELECT id FROM items WHERE name=%s AND category=%s
                            )
                        """, (item["id"], user_id, item_name, item["category"]))
                        
                        send_notification(
                            user_id,
                            f"Your consumable item '{item_name}' has been released. Please pick it up."
                        )

                        conn.commit()

                        # 🟢 CLEARER UI MESSAGES (NO MORE CONFUSION)
                        listbox.insert(
                            "end",
                            f"✅ Released ALL {quantity} × {item_name} using 1 RFID scan ({tag})"
                        )

                        messagebox.showinfo(
                            "Released",
                            f"Successfully released ALL {quantity} × {item_name} using 1 RFID scan.",
                            parent=scan_popup
                        )

                        # Logging stays unchanged
                        _admin_name = globals().get("ADMIN_NAME", "Admin")
                        log_admin_action(
                            _admin_name,
                            f"Released ALL {quantity} × '{item_name}' via single RFID scan ({tag})",
                            item_name=item_name,
                            user_name=name
                        )

                        # Remove UI row & refresh lists
                        tree.delete(sel)
                        popup.after(100, load_filtered)
                        popup.after(150, load_for_release)

                        scan_popup.destroy()
                        return

                except Exception as e:
                    conn.rollback()
                    messagebox.showerror("Error", f"RFID scan failed: {e}", parent=scan_popup)
                finally:
                    cur.close()
                    conn.close()

            entry.bind("<Return>", on_key)

            tk.Button(scan_popup, text="Enter RFID Code", bg="#27ae60", fg="white",
                      font=("Arial", 12, "bold"),
                      command=lambda: on_key(type("Event", (), {"keysym": "Return"})())).pack(pady=(0, 10))
            tk.Button(scan_popup, text="Close", bg="#800000", fg="white",
                      font=("Arial", 12, "bold"), command=scan_popup.destroy).pack(pady=10)
        tk.Button(bottom, text="Scan RFID to Release Selected", bg="#800000", fg="white",
                font=("Arial", 14, "bold"), command=scan_selected).pack(expand=True)
        tk.Button(popup, text="🔓 Scan RFID to Release Selected",bg="#800000", fg="white", 
                font=("Arial", 14, "bold"), command=scan_selected).pack(pady=20)



    def on_release_click(event):
        item_id = release_tree.identify_row(event.y)
        if not item_id:
            return
        values = release_tree.item(item_id, "values")
        if values:
            try:
                user_id = int(item_id)
            except ValueError:
                conn = get_connection()
                cur = conn.cursor(dictionary=True)
                cur.execute("SELECT id FROM users WHERE name=%s", (values[0],))
                user = cur.fetchone()
                cur.close()
                conn.close()
                if user:
                    user_id = user["id"]
                else:
                    return
            name, role = values[0], values[1]
            show_user_for_release(user_id, name, role)

    release_tree.bind("<Double-1>", on_release_click)


    # =========================================================
    # ---------------- FOR RETURN TAB ------------------------ #
    # =========================================================
    return_search_frame = tk.Frame(for_return_frame, bg="#ecf0f1")
    return_search_frame.pack(fill="x", pady=10)

    return_search_var = tk.StringVar()
    tk.Entry(return_search_frame, textvariable=return_search_var, font=("Arial", 14), width=40).pack(side="left", padx=5)
    tk.Button(return_search_frame, text="🔍 Search", bg="#800000", fg="white", font=("Arial", 12, "bold"),
              command=lambda: load_for_return(return_search_var.get().strip())).pack(side="left", padx=5)
    tk.Button(return_search_frame, text="🔄 Reset", bg="#800000", fg="white", font=("Arial", 12, "bold"),
              command=lambda: load_for_return()).pack(side="left", padx=5)
    tk.Label(for_return_frame, text="Users with Approved (Pending Return) Items",
             font=("Arial", 20, "bold"), bg="#ecf0f1", fg="#000000").pack(pady=10)
    
    return_cols = ("name", "role", "approved_count", "latest_approval")
    return_tree = ttk.Treeview(for_return_frame, columns=return_cols, show="headings", height=20)
    for col in return_cols:
        return_tree.heading(col, text=col.replace("_", " ").title())
        return_tree.column(col, width=250, anchor="center")
    return_tree.pack(fill="both", expand=True, padx=20, pady=10)

    def load_for_return(search_text=""):
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT 
                u.id AS user_id, 
                u.name, 
                u.role,
                COUNT(t.id) AS return_count,
                MAX(t.updated_at) AS latest_update
            FROM transactions t
            JOIN users u ON t.user_id = u.id
            JOIN items i ON t.item_id = i.id
            WHERE t.status = 'return_approved'
            AND i.category != 'consumables'
            GROUP BY u.id, u.name, u.role
            ORDER BY latest_update DESC
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()

        display_rows = []
        item_ids = []
        display_rows = []
        item_ids = []
        for r in rows:
            if search_text.lower() in r["name"].lower() or not search_text:
                item_ids.append(r["user_id"])
                display_rows.append((r["name"], r["role"], r["return_count"], r["latest_update"]))
        sync_treeview(return_tree, display_rows, item_ids=item_ids)

    def show_user_for_return(user_id, name, role):
        popup = tk.Toplevel(win)
        popup.title(f"{name}'s Pending Returns")
        popup.attributes("-fullscreen", True)
        popup.configure(bg="#f7e8f5")

        header = tk.Frame(popup, bg="#fff1fb", height=92)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text=f"🔁 Pending Returns of {name} ({role.title()})",
                 font=("Arial", 26, "bold"), bg="#fff1fb", fg="#1f1722", pady=15).pack(side="left", padx=24, fill="y")
        tk.Button(header, text="⬅ Close", bg="#800000", fg="white",
                  font=("Arial", 14, "bold"), command=popup.destroy).pack(side="right", padx=15)

        bottom = tk.Frame(popup, bg="#fff1fb", height=86)
        bottom.pack(side="bottom", fill="x")
        bottom.pack_propagate(False)

        # ✅ FILTER BAR
        filter_frame = tk.Frame(popup, bg="#ecf0f1")
        filter_frame.pack(fill="x", pady=10)
        tk.Label(filter_frame, text="🔍 Search:", bg="#ecf0f1", font=("Arial", 14, "bold")).pack(side="left", padx=10)
        search_var = tk.StringVar()
        search_entry = tk.Entry(filter_frame, textvariable=search_var, font=("Arial", 14), width=30)
        search_entry.pack(side="left", padx=5)
        tk.Button(filter_frame, text="Apply Filter", bg="#800000", fg="white",
                font=("Arial", 12, "bold"), command=lambda: load_filtered(search_var.get().strip())).pack(side="left", padx=5)
        tk.Button(filter_frame, text="Reset", bg="#800000", fg="white",
                font=("Arial", 12, "bold"), command=lambda: load_filtered("")).pack(side="left", padx=5)

        # Table
        columns = ("item_id", "item_name", "quantity", "type", "status", "created_at")
        tree = ttk.Treeview(popup, columns=columns, show="headings", height=25)
        for col in columns:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=220, anchor="center")
        tree.pack(fill="both", expand=True, pady=10)


        def load_filtered(search_text=""):
            for row in tree.get_children():
                tree.delete(row)

            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT 
                    t.id AS trans_id,
                    i.id AS item_id,
                    i.name AS item_name,
                    t.quantity,
                    t.type,
                    t.status,
                    t.created_at
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                WHERE t.user_id=%s AND t.status IN ('return_approved')
                ORDER BY t.created_at DESC
            """, (user_id,))

            rows = cur.fetchall()
            cur.close()
            conn.close()

            for r in rows:
                if (search_text.lower() in str(r["item_id"]).lower() or
                    search_text.lower() in r["item_name"].lower() or
                    search_text.lower() in r["type"].lower() or
                    search_text.lower() in r["status"].lower() or
                    search_text == ""):

                    tree.insert(
                        "",
                        "end",
                        iid=str(r["trans_id"]),
                        values=(r["item_id"], r["item_name"], r["quantity"], r["type"], r["status"], r["created_at"])
                    )


        # Initial load
        load_filtered()
        
        def scan_returned():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select an item first.", parent=popup)
                return

            sel = selected[0]
            trans_id = int(sel)
            values = tree.item(sel, "values")
            item_id = int(values[0])
            item_name = values[1]

            scan_popup = tk.Toplevel(popup)
            scan_popup.title("Scan RFID to Return")
            scan_popup.geometry("500x400")
            scan_popup.configure(bg="#ecf0f1")
            scan_popup.attributes("-topmost", True)

            tk.Label(scan_popup, text=f"Returning {item_name}",
                    font=("Arial", 18, "bold"), bg="#ecf0f1").pack(pady=15)
            tk.Label(scan_popup, text="Scan or manually type the RFID code, then press Enter.",
                    font=("Arial", 14), bg="#ecf0f1").pack(pady=10)
            entry = tk.Entry(scan_popup, font=("Arial", 14), width=34)
            entry.pack(pady=(0, 10), ipady=6)
            entry.focus_set()

            def on_key(event):
                if event.keysym != "Return":
                    return
                tag = entry.get().strip()
                entry.delete(0, tk.END)
                if not tag:
                    return

                conn = get_connection()
                cur = conn.cursor(dictionary=True)
                try:
                    cur.execute("""
                        SELECT id, name, rfid_code
                        FROM items
                        WHERE id = %s AND rfid_code = %s
                    """, (item_id, tag))
                    item = cur.fetchone()

                    if not item:
                        messagebox.showerror("Invalid RFID",
                                            f"❌ Tag {tag} does not match this item.",
                                            parent=scan_popup)
                        return

                    # ✅ Update both tables
                    cur.execute("UPDATE items SET status='available' WHERE id=%s", (item_id,))
                    cur.execute("""
                        UPDATE transactions
                        SET status='returned', returned_at=NOW(), return_time=NOW(), updated_at=NOW()
                        WHERE id=%s
                    """, (trans_id,))
                    cur.execute("""
                        UPDATE transactions
                        SET status='returned', returned_at=NOW(), return_time=NOW(), updated_at=NOW()
                        WHERE user_id=%s
                          AND item_id=%s
                          AND type IN ('borrow', 'reserve')
                          AND status='return_pending'
                        ORDER BY updated_at DESC
                        LIMIT 1
                    """, (user_id, item_id))
                    # Send RETURN notification
                    send_notification(
                        user_id,
                        f"Your item '{item_name}' has been successfully returned."
                    )
                    conn.commit()
                    messagebox.showinfo("Returned", f"{item_name} has been returned successfully!", parent=scan_popup)
                    log_admin_action(
                                admin_name="Admin",
                                action=f"Confirmed return of '{item_name}' via RFID (Tag: {tag})",
                                item_name=item_name,
                                user_name=name
                            )

                    # ✅ Remove immediately and refresh lists
                    tree.delete(sel)
                    popup.after(100, load_filtered)
                    popup.after(150, lambda: popup.destroy() if not tree.get_children() else None)

                    scan_popup.destroy()

                except Exception as e:
                    conn.rollback()
                    messagebox.showerror("Error", f"Return failed: {e}", parent=scan_popup)
                finally:
                    cur.close()
                    conn.close()

            entry.bind("<Return>", on_key)
            tk.Button(scan_popup, text="Enter RFID Code", bg="#27ae60", fg="white",
                    font=("Arial", 12, "bold"),
                    command=lambda: on_key(type("Event", (), {"keysym": "Return"})())).pack(pady=(0, 10))
            tk.Button(scan_popup, text="Close", bg="#800000", fg="white",
                    font=("Arial", 12, "bold"), command=scan_popup.destroy).pack(pady=10)


        tk.Button(bottom, text="Scan RFID to Confirm Return",
                  bg="#800000", fg="white", font=("Arial", 14, "bold"),
                  command=scan_returned).pack(expand=True)


        tk.Button(popup, text="🔁 Scan RFID to Confirm Return",
                  bg="#800000", fg="white", font=("Arial", 14, "bold"),
                  command=scan_returned).pack(expand=True)

    def on_return_click(event):
        item_id = return_tree.identify_row(event.y)
        if not item_id:
            return
        values = return_tree.item(item_id, "values")
        if values:
            try:
                user_id = int(item_id)
            except ValueError:
                conn = get_connection()
                cur = conn.cursor(dictionary=True)
                cur.execute("SELECT id FROM users WHERE name=%s", (values[0],))
                user = cur.fetchone()
                cur.close()
                conn.close()
                if user:
                    user_id = user["id"]
                else:
                    return
            name, role = values[0], values[1]
            show_user_for_return(user_id, name, role)

    return_tree.bind("<Double-1>", on_return_click)

    def auto_refresh_return():
        load_for_return(return_search_var.get().strip())
        win.after(5000, auto_refresh_return)
    auto_refresh_return()

    # =========================================================
    # ---------------- HISTORY TAB --------------------------- #
    # =========================================================
    hist_search_frame = tk.Frame(history_frame, bg="#ecf0f1")
    hist_search_frame.pack(fill="x", pady=10)
    button_frame = tk.Frame(hist_search_frame, bg="#ecf0f1")
    button_frame.pack(side="left")

    tk.Label(hist_search_frame, text="Search:", font=("Arial", 14), bg="#ecf0f1").pack(side="left", padx=5)
    hist_search_var = tk.StringVar()
    tk.Entry(hist_search_frame, textvariable=hist_search_var, font=("Arial", 14), width=40).pack(side="left", padx=5)
    tk.Button(hist_search_frame, text="🔍 Search", bg="#800000", fg="white", font=("Arial", 12, "bold"),
              command=lambda: load_history(hist_search_var.get().strip())).pack(side="left", padx=5)
    tk.Button(hist_search_frame, text="🔄 Reset", bg="#800000", fg="white", font=("Arial", 12, "bold"),
              command=lambda: load_history()).pack(side="left", padx=5)
    tk.Button(hist_search_frame, text="📊 Report", bg="#800000", fg="white",
              font=("Arial", 12, "bold"),
              command=lambda: open_history_report(win, user_type="faculty")).pack(side="left", padx=5)
    tk.Button(hist_search_frame, text="📅 Calendar View", bg="#800000", fg="white",
          font=("Arial", 12, "bold"),
          command=lambda: open_calendar_view(win)).pack(side="left", padx=5)
    tk.Button(hist_search_frame, text="📦 R & R", bg="#800000", fg="white",
          font=("Arial", 12, "bold"),
          command=lambda: open_release_return_history(win)).pack(side="left", padx=5)

    hist_cols = ("User", "Role", "Total Transactions")
    hist_tree = ttk.Treeview(history_frame, columns=hist_cols, show="headings", height=20)
    for col in hist_cols:
        hist_tree.heading(col, text=col)
        hist_tree.column(col, width=250 if col == "User" else 200, anchor="center")
    hist_tree.pack(fill="both", expand=True, padx=20, pady=10)


    def load_history(search_text=""):
        auto_expire_reservations()
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            # ✅ Combine both active and archived users
            # ✅ Count all types of transactions for each user
            cur.execute("""
                SELECT 
                    COALESCE(u.name, a.name) AS username,
                    COALESCE(u.role, a.role) AS role,
                    COUNT(t.id) AS total_transactions
                FROM transactions t
                LEFT JOIN users u ON t.user_id = u.id
                LEFT JOIN archived_users a ON t.user_id = a.id
                GROUP BY username, role
                ORDER BY total_transactions DESC
            """)
            rows = cur.fetchall()
        finally:
            cur.close()
            conn.close()

        st = (search_text or "").strip().lower()
        display_rows = []
        item_ids = []

        for r in rows:
            username = r.get("username") or "—"
            role = r.get("role") or "—"
            total = r.get("total_transactions") or 0

            if not st or st in username.lower() or st in role.lower():
                item_ids.append(f"{username}|{role}")
                display_rows.append((username, role, total))
        sync_treeview(hist_tree, display_rows, item_ids=item_ids)

    def open_user_history(username):
        popup = tk.Toplevel(win)
        popup.title(f"{username}'s Transaction History")
        popup.attributes("-fullscreen", True)
        popup.configure(bg="#ecf0f1")

        header = tk.Frame(popup, bg="#800000")
        header.pack(fill="x")
        tk.Label(header, text=f"📋 Transaction History: {username}",
                font=("Arial", 26, "bold"), bg="#800000", fg="white", pady=15).pack(side="left", padx=20)
        tk.Button(header, text="⬅ Close", bg="#800000", fg="white",
                font=("Arial", 14, "bold"), command=popup.destroy).pack(side="right", padx=15)

        bottom = tk.Frame(popup, bg="#ecf0f1", height=86)
        bottom.pack(side="bottom", fill="x")
        bottom.pack_propagate(False)

        # Create table for user details
        columns = ("item_name", "type", "status", "quantity", "created_at", "reserve_date", "reserve_time")
        user_tree = ttk.Treeview(popup, columns=columns, show="headings", height=25)
        for col in columns:
            user_tree.heading(col, text=col.replace("_", " ").title())
            user_tree.column(col, width=200, anchor="center")
        user_tree.pack(fill="both", expand=True, pady=10)

        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            # ✅ Fetch all transactions for this user (borrow, reserve, return)
            cur.execute("""
                SELECT 
                    t.id,
                    i.name AS item_name,
                    t.type,
                    t.status,
                    t.quantity,
                    t.created_at,
                    t.reserve_date,
                    t.reserve_time
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                LEFT JOIN users u ON t.user_id = u.id
                LEFT JOIN archived_users a ON t.user_id = a.id
                WHERE COALESCE(u.name, a.name) = %s
                ORDER BY t.created_at DESC
            """, (username,))
            rows = cur.fetchall()
        finally:
            cur.close()
            conn.close()

        if not rows:
            tk.Label(popup, text="No transaction records found for this user.",
                    font=("Arial", 16), bg="#ecf0f1", fg="red").pack(pady=30)
            return

        # ✅ Insert the user's transactions into the popup table
        for r in rows:
            user_tree.insert(
                "",
                "end",
                values=(
                    r["item_name"],
                    r["type"],
                    r["status"],
                    r["quantity"],
                    r["created_at"],
                    r["reserve_date"] or "—",
                    r["reserve_time"] or "—"
                )
            )
            

# =========================================================
# ---------------- CALENDAR VIEW WINDOW ------------------- #
# =========================================================
    def open_calendar_view(root):
        import datetime
        from tkinter import ttk, StringVar
        from db import get_connection

        def load_calendar(filter_mode="Upcoming Only"):
            # Clear old rows
            for row in tree.get_children():
                tree.delete(row)

            conn = get_connection()
            cur = conn.cursor()

            base_query = """
                SELECT COALESCE(u.name, a.name) AS username,
                    i.name AS item_name,
                    t.reserve_date,
                    t.reserve_time,
                    t.status
                FROM transactions t
                LEFT JOIN users u ON t.user_id = u.id
                LEFT JOIN archived_users a ON t.user_id = a.id
                JOIN items i ON t.item_id = i.id
                WHERE t.type='reserve'
            """

            # Apply filter based on selection
            if filter_mode == "Upcoming Only":
                base_query += """
                AND t.status IN ('approved', 'released', 'pending')
                AND t.reserve_date >= CURDATE()
                """
            else:  # "All Reservations"
                base_query += """
                AND t.status IN ('approved', 'released', 'pending', 'expired', 'returned', 'rejected', 'return_pending', 'return_approved', 'return_rejected')
                """

            base_query += " ORDER BY t.reserve_date, t.reserve_time"

            cur.execute(base_query)
            reservations = cur.fetchall()
            cur.close()
            conn.close()

            for r in reservations:
                tree.insert("", "end", values=r)

        # --- Main Window Setup ---
        cal_win = tk.Toplevel(root)
        cal_win.title("📅 Reservation Calendar")
        cal_win.geometry("950x600")
        cal_win.configure(bg="#ecf0f1")

        today = datetime.date.today()

        # --- Header Bar ---
        header = tk.Frame(cal_win, bg="#800000")
        header.pack(fill="x")
        tk.Label(header, text=f"Reservation Calendar — {today.strftime('%B %Y')}",
                font=("Arial", 18, "bold"), bg="#800000", fg="white", pady=10).pack(side="left", padx=20)

        # --- Filter Controls ---
        filter_frame = tk.Frame(cal_win, bg="#ecf0f1")
        filter_frame.pack(fill="x", pady=10)

        tk.Label(filter_frame, text="Show:", font=("Arial", 12, "bold"), bg="#ecf0f1").pack(side="left", padx=10)
        filter_var = StringVar(value="Upcoming Only")
        filter_menu = ttk.Combobox(filter_frame, textvariable=filter_var, state="readonly",
                                values=["Upcoming Only", "All Reservations"], width=20)
        filter_menu.pack(side="left", padx=5)
        tk.Button(filter_frame, text="Apply", bg="#510400", fg="white", font=("Arial", 11, "bold"),
                command=lambda: load_calendar(filter_var.get())).pack(side="left", padx=10)

        # --- Treeview Table ---
        frame = tk.Frame(cal_win, bg="#ecf0f1")
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        cols = ("Faculty", "Item", "Date", "Time", "Status")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=20)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=170, anchor="center")
        tree.pack(fill="both", expand=True, pady=10)

        # --- Initial Load ---
        load_calendar()
    

    # ================= USER HISTORY POPUP =================
    def show_user_history(user_id, name, role):
        hist_popup = tk.Toplevel(win)
        hist_popup.title(f"{name}'s History")
        hist_popup.attributes("-fullscreen", True)
        win.focus_force()
        hist_popup.configure(bg="#ecf0f1")

        # Header
        header = tk.Frame(hist_popup, bg="#800000")
        header.pack(fill="x")
        tk.Label(header, text=f"📜 History of {name} ({role.title()})",
                 font=("Arial", 24, "bold"), bg="#800000", fg="white", pady=15).pack(side="left", padx=20)
        tk.Button(header, text="⬅ Back", bg="#800000", fg="white",
                  font=("Arial", 14, "bold"), command=hist_popup.destroy).pack(side="right", padx=15)

        # Search & Filter Bar
        top_bar = tk.Frame(hist_popup, bg="#ecf0f1")
        top_bar.pack(fill="x", pady=10)

        tk.Label(top_bar, text="Search:", font=("Arial", 14), bg="#ecf0f1").pack(side="left", padx=10)
        search_var = tk.StringVar()
        search_entry = tk.Entry(top_bar, textvariable=search_var, font=("Arial", 14), width=30)
        search_entry.pack(side="left", padx=5)

        tk.Label(top_bar, text="Filter by:", font=("Arial", 14), bg="#ecf0f1").pack(side="left", padx=10)
        filter_var = tk.StringVar(value="All")
        options = ["All", "Borrowed", "Returned", "Released", "Reserved"]
        filter_menu = ttk.Combobox(top_bar, textvariable=filter_var, values=options,
                                   state="readonly", width=15)
        filter_menu.pack(side="left", padx=5)

        tk.Button(top_bar, text="🔍 Apply", bg="#800000", fg="white",
                  font=("Arial", 12, "bold"),
                  command=lambda: load_user_history(search_var.get().strip(), filter_var.get())).pack(side="left", padx=5)

        # Table
        columns = ("item_name", "category", "type", "status", "created_at")
        hist_user_tree = ttk.Treeview(hist_popup, columns=columns, show="headings", height=25)
        for col in columns:
            hist_user_tree.heading(col, text=col.replace("_", " ").title())
            hist_user_tree.column(col, width=200, anchor="center")
        hist_user_tree.pack(fill="both", expand=True, padx=20, pady=10)

        def _norm(s):
            return (s or "").strip().lower()

        def load_user_history(search_text="", filter_type="All"):
            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT i.name AS item_name, i.category, t.type, t.status, t.created_at
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                WHERE t.user_id=%s
                ORDER BY t.created_at DESC
            """, (user_id,))
            rows = cur.fetchall()
            cur.close()
            conn.close()

            search_text = _norm(search_text)
            borrowed_statuses = {"borrow", "borrowed"}
            returned_statuses = {"returned", "return_approved"}
            released_statuses = {"released"}
            reserved_statuses = {"reserved", "return_pending"}

            display_rows = []
            item_ids = []
            for index, r in enumerate(rows):
                item = _norm(r.get("item_name"))
                cat = _norm(r.get("category"))
                typ = _norm(r.get("type"))
                stat = _norm(r.get("status"))

                matches_search = (
                    not search_text
                    or search_text in item
                    or search_text in cat
                    or search_text in typ
                    or search_text in stat
                )

                matches_filter = (
                    filter_type == "All"
                    or (filter_type == "Borrowed" and (typ in borrowed_statuses or stat in borrowed_statuses))
                    or (filter_type == "Returned" and (typ in returned_statuses or stat in returned_statuses))
                    or (filter_type == "Released" and (typ in released_statuses or stat in released_statuses))
                    or (filter_type == "Reserved" and (typ == "reserve" or stat in reserved_statuses))
                )

                if matches_search and matches_filter:
                    item_ids.append(f"{r['created_at']}|{r['item_name']}|{index}")
                    display_rows.append((
                        r["item_name"], r["category"], r["type"], r["status"], r["created_at"]
                    ))
            sync_treeview(hist_user_tree, display_rows, item_ids=item_ids)

        def auto_refresh():
            load_user_history(search_var.get().strip(), filter_var.get())
            hist_popup.after(5000, auto_refresh)

        search_entry.bind("<Return>", lambda e: load_user_history(search_var.get().strip(), filter_var.get()))
        filter_menu.bind("<<ComboboxSelected>>", lambda e: load_user_history(search_var.get().strip(), filter_var.get()))
        load_user_history()
        auto_refresh()
    def open_release_return_history(root, default_filter="All"):
        return open_release_return_history_window(root, default_filter)
        import csv
        from tkinter import filedialog

        win = tk.Toplevel(root)
        win.title("📦 Released & Returned Items History")
        win.attributes("-fullscreen", True)
        win.configure(bg="#ecf0f1")
        win.focus_force()

        # --- Header ---
        header = tk.Frame(win, bg="#800000")
        header.pack(fill="x")
        tk.Label(header, text="📦 Released & Returned Items History",
                font=("Arial", 26, "bold"), bg="#800000", fg="white", pady=15).pack(side="left", padx=20)
        tk.Button(header, text="⬅ Close", bg="#800000", fg="white",
                font=("Arial", 14, "bold"), command=win.destroy).pack(side="right", padx=15)

        # --- Search + Filter Bar ---
        filter_frame = tk.Frame(win, bg="#ecf0f1")
        filter_frame.pack(fill="x", pady=10)

        tk.Label(filter_frame, text="Search:", font=("Arial", 14), bg="#ecf0f1").pack(side="left", padx=10)
        search_var = tk.StringVar()
        tk.Entry(filter_frame, textvariable=search_var, font=("Arial", 14), width=40).pack(side="left", padx=5)

        tk.Label(filter_frame, text="Category:", font=("Arial", 14), bg="#ecf0f1").pack(side="left", padx=10)
        filter_var = tk.StringVar(value=default_filter)
        filter_menu = ttk.Combobox(filter_frame, textvariable=filter_var,
                                values=["All", "Released", "Returned"], state="readonly", width=15)
        filter_menu.pack(side="left", padx=5)

        tk.Button(filter_frame, text="🔍 Search", bg="#800000", fg="white",
                font=("Arial", 12, "bold"),
                command=lambda: load_history_data(search_var.get().strip(), filter_var.get())).pack(side="left", padx=5)
        
        tk.Button(filter_frame, text="🔄 Reset", bg="#800000", fg="white",
                font=("Arial", 12, "bold"),
                command=lambda: [search_var.set(""), filter_var.set("All"), load_history_data("", "All")]).pack(side="left", padx=5)
        
        tk.Button(filter_frame, text="📤 Export CSV", bg="#800000", fg="white",
                font=("Arial", 12, "bold"),
                command=lambda: export_to_csv()).pack(side="left", padx=5)

        tk.Button(filter_frame, text="🧾 Print Summary", bg="#800000", fg="white",
                font=("Arial", 12, "bold"),
                command=lambda: print_summary()).pack(side="left", padx=5)

        # --- Table ---
        cols = ("User", "Role", "Item Name", "Quantity", "Type", "Status", "Updated At")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=25)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=220, anchor="center")
        tree.pack(fill="both", expand=True, padx=20, pady=10)

        # --- Summary Bar ---
        summary_frame = tk.Frame(win, bg="#800000")
        summary_frame.pack(fill="x")
        summary_label = tk.Label(summary_frame,
                                text="🧾 Summary: Released: 0 | Returned: 0 | Total: 0",
                                bg="#800000", fg="white", font=("Arial", 12, "bold"))
        summary_label.pack(pady=5)

        # --- Load Function ---
        def load_history_data(search_text="", category="All"):
            for row in tree.get_children():
                tree.delete(row)

            conn = get_connection()
            cur = conn.cursor(dictionary=True)

            base_query = """
                SELECT 
                    COALESCE(u.name, a.name) AS username,
                    COALESCE(u.role, a.role) AS role,
                    i.name AS item_name,
                    t.quantity,
                    t.type,
                    t.status,
                    COALESCE(t.updated_at, t.created_at) AS updated_at
                FROM transactions t
                LEFT JOIN users u ON t.user_id = u.id
                LEFT JOIN archived_users a ON t.user_id = a.id
                JOIN items i ON t.item_id = i.id
                WHERE t.status IN ('released', 'returned')
            """

            if category == "Released":
                base_query += " AND t.status='released'"
            elif category == "Returned":
                base_query += " AND t.status='returned'"

            base_query += " ORDER BY t.updated_at DESC"
            cur.execute(base_query)
            rows = cur.fetchall()
            cur.close()
            conn.close()

            st = (search_text or "").strip().lower()
            released_count = returned_count = 0

            for r in rows:
                username = r["username"] or "—"
                role = r["role"] or "—"
                item = r["item_name"] or "—"
                qty = r["quantity"] or 0
                typ = r["type"] or "—"
                stat = r["status"] or "—"
                updated = r["updated_at"] or "—"

                if not st or any(st in str(v).lower() for v in [username, role, item, typ, stat]):
                    tree.insert("", "end", values=(username, role, item, qty, typ, stat, updated))
                    if stat == "released":
                        released_count += 1
                    elif stat == "returned":
                        returned_count += 1

            total = released_count + returned_count
            draw_summary_graph(total_users, total_tx, total_borrowed, total_released, total_returned, total_reserved)
        
    # Stop here after building the active Transactions UI. The code below is an
    # obsolete inline report screen and is superseded by the top-level report
    # windows later in this file.
    return

     # ============================
    # NEW SEARCH HEADER (LIVE SEARCH)
    # ============================
    control_frame = tk.Frame(win, bg="#800000")
    control_frame.pack(fill="x", padx=0, pady=0)

    tk.Label(control_frame, text="Search User:", bg="#800000", fg="white", font=("Arial", 12, "bold")).pack(side="left", padx=(6,4))

    search_var = tk.StringVar()
    search_entry = tk.Entry(control_frame, textvariable=search_var, font=("Arial", 12), width=30)
    search_entry.pack(side="left", padx=(0,10))

    def trigger_search(event=None):
        load_grouped()

    search_entry.bind("<KeyRelease>", trigger_search)

    # BUTTONS
    tk.Button(control_frame, text="Reset", font=("Arial", 12), 
              command=lambda: (search_var.set(""), load_grouped())).pack(side="left", padx=4)

    # Show archived checkbox
    show_arch_var = tk.BooleanVar(value=True)
    tk.Checkbutton(control_frame, text="Show Archived Users",
                   variable=show_arch_var, bg="#800000", fg="white", selectcolor="#800000",
                   command=load_grouped).pack(side="left", padx=12)

    tk.Button(control_frame, text="Export CSV", font=("Arial", 12),
              command=lambda: export_to_csv()).pack(side="left", padx=10)

    tk.Button(control_frame, text="Close", font=("Arial", 12),
              command=win.destroy).pack(side="right", padx=10)

    # --- END: Calendar + Time Range Controls -----------------------------------


    # Table - grouped per user ---------------------------------------------------------
    cols = ("Username", "Role", "Borrowed", "Released", "Returned", "Reserved", "Total")
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=160, anchor="center")
    tree.pack(fill="both", expand=True, padx=12, pady=8)

    summary_frame = tk.Frame(win, bg="#fff7ff", highlightbackground="#d8b9e4", highlightthickness=1)
    summary_frame.pack(fill="x", padx=12, pady=(0, 10))
    summary_canvas = tk.Canvas(summary_frame, height=120, bg="#fff7ff", highlightthickness=0)
    summary_canvas.pack(fill="x", expand=True, padx=12, pady=8)




    # Double-click → open that user's detailed history ---------------------------------
    def on_user_double_click(event):
        rowid = tree.identify_row(event.y)
        if not rowid:
            return
        vals = tree.item(rowid, "values")
        if not vals:
            return
        username = vals[0]
        # ask DB for user id (prefers active user, falls back to archived)
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute("SELECT id FROM users WHERE name=%s", (username,))
            u = cur.fetchone()
            if not u:
                # try archived users
                cur.execute("SELECT id FROM archived_users WHERE name=%s", (username,))
                u = cur.fetchone()
            if u:
                open_user_history(u["id"], username, vals[1])
            else:
                messagebox.showwarning("Not Found", f"User '{username}' not found in DB.")
        finally:
            cur.close()
            conn.close()

    tree.bind("<Double-1>", on_user_double_click)

    # Per-user history popup ----------------------------------------------------------
    def open_user_history(target_user_id, username, role):
        hist_win = tk.Toplevel(win)
        hist_win.title(f"{username} — Transaction History")
        hist_win.attributes("-fullscreen", True)
        hist_win.configure(bg="#ecf0f1")

        header = tk.Frame(hist_win, bg="#800000")
        header.pack(fill="x")
        tk.Label(header, text=f"📋 Transaction History: {username} ({role})",
                 font=("Arial", 22, "bold"), bg="#800000", fg="white", pady=12).pack(side="left", padx=16)
        tk.Button(header, text="⬅ Close", bg="#800000", fg="white", font=("Arial", 12, "bold"),
                  command=hist_win.destroy).pack(side="right", padx=14)

        # filter in popup
        fframe = tk.Frame(hist_win, bg="#ecf0f1")
        fframe.pack(fill="x", pady=8)
        tk.Label(fframe, text="Search:", bg="#ecf0f1").pack(side="left", padx=6)
        s_var = tk.StringVar()
        s_entry = tk.Entry(fframe, textvariable=s_var, width=30)
        s_entry.pack(side="left", padx=6)
        t_var = tk.StringVar(value="All")
        t_menu = ttk.Combobox(fframe, textvariable=t_var, values=["All", "Borrow", "Released", "Returned", "Reserved"],
                              state="readonly", width=12)
        t_menu.pack(side="left", padx=8)
        tk.Button(fframe, text="Apply", command=lambda: load_user_history()).pack(side="left", padx=8)

        cols2 = ("Item", "Category", "Type", "Status", "Qty", "Created At", "Released At", "Returned At")
        utree = ttk.Treeview(hist_win, columns=cols2, show="headings")
        for c in cols2:
            utree.heading(c, text=c)
            utree.column(c, width=160, anchor="center")
        utree.pack(fill="both", expand=True, padx=12, pady=10)

        # load user history
        def load_user_history():
            for r in utree.get_children():
                utree.delete(r)

            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            q = """
                SELECT i.name AS item_name, i.category, t.type, t.status, t.quantity,
                       t.created_at, t.released_at, t.returned_at
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                WHERE t.user_id = %s
                ORDER BY t.created_at DESC
            """
            try:
                cur.execute(q, (target_user_id,))
                rows = cur.fetchall()
            finally:
                cur.close()
                conn.close()

            st = (s_var.get() or "").strip().lower()
            typf = (t_var.get() or "All").lower()

            for r in rows:
                item = r["item_name"] or "—"
                cat = r["category"] or "—"
                typ = r["type"] or "—"
                stat = r["status"] or "—"
                qty = r["quantity"] or 0
                created = r["created_at"] or "—"
                released = r.get("released_at") or "—"
                returned = r.get("returned_at") or "—"

                if st and (st not in str(item).lower() and st not in str(cat).lower() and st not in str(typ).lower() and st not in str(stat).lower()):
                    continue
                if typf != "all" and typf not in typ.lower() and typf not in stat.lower():
                    continue

                utree.insert("", "end", values=(item, cat, typ, stat, qty, created, released, returned))

        load_user_history()

    def open_user_selection_popup(parent, show_archived):
        """
        Opens a small popup that lists users with a search bar.
        Returns (user_id, name, role) or (None, None, None) if cancelled.
        """
        sel_res = {"user": None}

        popup = tk.Toplevel(parent)
        popup.title("Select User")
        popup.transient(parent)
        popup.grab_set()
        popup.geometry("520x460")
        popup.configure(bg="#ecf0f1")

        tk.Label(popup, text="Search user:", bg="#ecf0f1").pack(anchor="w", padx=12, pady=(12,4))
        s_var = tk.StringVar()
        s_entry = tk.Entry(popup, textvariable=s_var, font=("Arial", 12), width=40)
        s_entry.pack(padx=12)

        list_frame = tk.Frame(popup, bg="#ecf0f1")
        list_frame.pack(fill="both", expand=True, padx=12, pady=8)

        listbox = tk.Listbox(list_frame, font=("Arial", 12), activestyle="none")
        listbox.pack(side="left", fill="both", expand=True)
        scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=listbox.yview)
        scrollbar.pack(side="right", fill="y")
        listbox.config(yscrollcommand=scrollbar.set)

        # load users from DB
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            if show_archived:
                cur.execute("SELECT id, name, role FROM users UNION SELECT id, name, role FROM archived_users ORDER BY name")
            else:
                cur.execute("SELECT id, name, role FROM users ORDER BY name")
            users = cur.fetchall()
        finally:
            cur.close()
            conn.close()

        # store mapping from listbox index to user tuple
        user_map = []
        for u in users:
            display = f"{u['name']} ({u['role']})"
            listbox.insert("end", display)
            user_map.append((u["id"], u["name"], u["role"]))

        def filter_list(_=None):
            q = s_var.get().strip().lower()
            listbox.delete(0, "end")
            for u in user_map:
                if q == "" or q in u[1].lower() or q in (u[2] or "").lower():
                    listbox.insert("end", f"{u[1]} ({u[2]})")

        s_entry.bind("<KeyRelease>", filter_list)

        def on_select():
            idx = listbox.curselection()
            if not idx:
                messagebox.showwarning("No selection", "Please select a user.", parent=popup)
                return
            # find nth shown element -> need to re-map (simple approach: re-filter to find nth)
            q = s_var.get().strip().lower()
            shown = []
            for u in user_map:
                if q == "" or q in u[1].lower() or q in (u[2] or "").lower():
                    shown.append(u)
            chosen = shown[idx[0]]
            sel_res["user"] = chosen  # (id, name, role)
            popup.grab_release()
            popup.destroy()

        def on_cancel():
            popup.grab_release()
            popup.destroy()

        btn_frame = tk.Frame(popup, bg="#ecf0f1")
        btn_frame.pack(side="bottom", pady=12)
        tk.Button(btn_frame, text="Select", width=12, command=on_select, bg="#800000", fg="white").pack(side="left", padx=8)
        tk.Button(btn_frame, text="Cancel", width=12, command=on_cancel).pack(side="left", padx=8)

        popup.wait_window()
        return sel_res["user"]  # either (id, name, role) or None


    def export_to_csv():
        """
        Export modal with:
          - grouped-columns selection
          - Select User (search popup)
          - Select All Users
          - Preset date filters (None/Daily/Weekly/Monthly/Yearly/Custom)
          - Custom calendar popup (start/end DateEntry)
          - Exports:
              * grouped export (tree contents) OR
              * single-user detailed history OR
              * all-users detailed history (single combined CSV)
        """
        from tkcalendar import DateEntry
        import datetime

        available = ["Username", "Role", "Borrowed", "Released", "Returned", "Reserved", "Total"]
        default = available.copy()

        dlg = tk.Toplevel(win)
        dlg.title("Export CSV")
        dlg.transient(win)
        dlg.grab_set()
        dlg.geometry("720x480")
        dlg.configure(bg="#ecf0f1")

        # --- Header text
        tk.Label(dlg, text="Export Options", font=("Arial", 14, "bold"), bg="#ecf0f1").pack(anchor="w", padx=12, pady=(10,2))

        # --- grouped columns checkboxes
        tk.Label(dlg, text="Select grouped columns to export:", bg="#ecf0f1").pack(anchor="w", padx=12)
        checks_frame = tk.Frame(dlg, bg="#ecf0f1")
        checks_frame.pack(fill="x", padx=12, pady=(4,6))
        var_map = {}
        for col in available:
            var = tk.BooleanVar(value=(col in default))
            cb = tk.Checkbutton(checks_frame, text=col, variable=var, bg="#ecf0f1", anchor="w", font=("Segoe UI", 11))
            cb.pack(anchor="w")
            var_map[col] = var

        # --- user selection + select-all option
        select_frame = tk.Frame(dlg, bg="#ecf0f1")
        select_frame.pack(fill="x", padx=12, pady=(6,6))

        selected_user = {"id": None, "name": None, "role": None}
        def open_user_picker_inner():
            res = open_user_selection_popup(dlg, show_arch_var.get())
            if res:
                selected_user["id"], selected_user["name"], selected_user["role"] = res
                sel_lbl.config(text=f"Selected user: {selected_user['name']} ({selected_user['role']})")
                select_all_var.set(False)
            else:
                selected_user["id"] = None
                selected_user["name"] = None
                selected_user["role"] = None
                sel_lbl.config(text="Selected user: (none)")

        tk.Button(select_frame, text="Choose User…", command=open_user_picker_inner, bg="#800000", fg="white").pack(side="left")
        sel_lbl = tk.Label(select_frame, text="Selected user: (none)", bg="#ecf0f1", font=("Arial", 11))
        sel_lbl.pack(side="left", padx=12)

        select_all_var = tk.BooleanVar(value=False)
        def on_select_all_toggled():
            if select_all_var.get():
                selected_user["id"] = None
                selected_user["name"] = None
                selected_user["role"] = None
                sel_lbl.config(text="Selected user: (none)")
            update_preview()
        tk.Checkbutton(select_frame, text="Select All Users (single CSV for all users)", variable=select_all_var,
                       command=on_select_all_toggled, bg="#ecf0f1", anchor="w").pack(side="left", padx=12)

        # --- Date filter presets + calendar button
        date_frame = tk.Frame(dlg, bg="#ecf0f1")
        date_frame.pack(fill="x", padx=12, pady=(4,6))

        tk.Label(date_frame, text="Date Filter:", bg="#ecf0f1").pack(side="left", padx=(0,6))

        preset_var = tk.StringVar(value="None")
        preset_menu = ttk.Combobox(date_frame, textvariable=preset_var, state="readonly",
                                   values=["None", "Daily", "Weekly", "Monthly", "Yearly", "Custom"], width=12)
        preset_menu.pack(side="left", padx=(0,8))

        # preview of selected date range
        date_preview_var = tk.StringVar(value="(no date filter)")
        date_preview_lbl = tk.Label(date_frame, textvariable=date_preview_var, bg="#ecf0f1")
        date_preview_lbl.pack(side="left", padx=(8,6))

        # internal storage for custom dates
        custom_start = {"date": None}
        custom_end = {"date": None}

        def open_calendar_popup():
            # small modal with two DateEntry to choose start and end dates
            cal = tk.Toplevel(dlg)
            cal.title("Choose Date Range")
            cal.transient(dlg)
            cal.grab_set()
            cal.geometry("420x180")
            cal.configure(bg="#ecf0f1")

            tk.Label(cal, text="Start Date:", bg="#ecf0f1").pack(anchor="w", padx=12, pady=(8,0))
            start_de = DateEntry(cal, date_pattern="yyyy-mm-dd", width=12)
            start_de.pack(anchor="w", padx=12)
            tk.Label(cal, text="End Date:", bg="#ecf0f1").pack(anchor="w", padx=12, pady=(8,0))
            end_de = DateEntry(cal, date_pattern="yyyy-mm-dd", width=12)
            end_de.pack(anchor="w", padx=12)

            def on_apply_dates():
                try:
                    s = start_de.get_date()
                    e = end_de.get_date()
                    if s > e:
                        messagebox.showwarning("Invalid range", "Start date must be before or equal to end date.", parent=cal)
                        return
                    custom_start["date"] = s
                    custom_end["date"] = e
                    preset_var.set("Custom")
                    update_preview()
                    cal.grab_release()
                    cal.destroy()
                except Exception as ex:
                    messagebox.showerror("Error", f"Invalid date selection: {ex}", parent=cal)

            btnf = tk.Frame(cal, bg="#ecf0f1")
            btnf.pack(side="bottom", pady=12)
            tk.Button(btnf, text="Apply", width=12, command=on_apply_dates, bg="#800000", fg="white").pack(side="left", padx=8)
            tk.Button(btnf, text="Cancel", width=12, command=lambda: (cal.grab_release(), cal.destroy())).pack(side="left", padx=8)

            cal.wait_window()

        # calendar button
        tk.Button(date_frame, text="Choose Date Range…", command=open_calendar_popup, bg="#800000", fg="white").pack(side="left", padx=(8,8))

        # helper to compute date range based on preset/custom
        def compute_date_range():
            sel = preset_var.get()
            today = datetime.date.today()
            if sel == "None" or not sel:
                return None, None
            if sel == "Daily":
                return datetime.datetime.combine(today, datetime.time.min), datetime.datetime.combine(today, datetime.time.max)
            if sel == "Weekly":
                start = today - datetime.timedelta(days=7)
                return datetime.datetime.combine(start, datetime.time.min), datetime.datetime.combine(today, datetime.time.max)
            if sel == "Monthly":
                start = today - datetime.timedelta(days=30)
                return datetime.datetime.combine(start, datetime.time.min), datetime.datetime.combine(today, datetime.time.max)
            if sel == "Yearly":
                start = today - datetime.timedelta(days=365)
                return datetime.datetime.combine(start, datetime.time.min), datetime.datetime.combine(today, datetime.time.max)
            if sel == "Custom":
                if custom_start["date"] and custom_end["date"]:
                    s = custom_start["date"]
                    e = custom_end["date"]
                    return datetime.datetime.combine(s, datetime.time.min), datetime.datetime.combine(e, datetime.time.max)
                return None, None
            return None, None

        # --- Preview label that shows header / date filter summary
        preview_frame = tk.Frame(dlg, bg="#ecf0f1")
        preview_frame.pack(fill="x", padx=12, pady=(6,8))
        preview_lbl = tk.Label(preview_frame, text="", bg="#ffffff", relief="solid", bd=1, padx=6, pady=6, anchor="w", width=92)
        preview_lbl.pack()

        def update_preview():
            # header preview
            if select_all_var.get() or selected_user["id"]:
                hdr = ["username", "role"] if select_all_var.get() else []
                hdr += ["type", "item_name", "category", "quantity", "status", "created_at", "approved_at", "release_time", "return_time"]
                header_txt = ", ".join(hdr)
            else:
                sel = [c for c in available if var_map[c].get()]
                header_txt = ", ".join(sel) if sel else "<no columns selected>"

            # date preview
            s_dt, e_dt = compute_date_range()
            if s_dt and e_dt:
                date_txt = f" | Date range: {s_dt.strftime('%Y-%m-%d')} → {e_dt.strftime('%Y-%m-%d')}"
            else:
                date_txt = " | Date range: (none)"

            preview_lbl.config(text=header_txt + date_txt)
            # update small label next to presets
            if s_dt and e_dt:
                date_preview_var.set(f"{s_dt.strftime('%Y-%m-%d')} → {e_dt.strftime('%Y-%m-%d')}")
            else:
                date_preview_var.set("(no date filter)")

        # register triggers
        for v in var_map.values():
            v.trace_add("write", lambda *a: update_preview())
        preset_var.trace_add("write", lambda *a: update_preview())
        select_all_var.trace_add("write", lambda *a: update_preview())

        update_preview()

        # --- bottom centered buttons (export / cancel)
        def on_ok():
            # validation
            if select_all_var.get() and selected_user["id"]:
                messagebox.showwarning("Selection conflict", "Either choose a single user OR Select All Users — not both.", parent=dlg)
                return

            if not select_all_var.get() and not selected_user["id"]:
                chosen_cols = [c for c in available if var_map[c].get()]
                if not chosen_cols:
                    messagebox.showwarning("No columns", "Select at least one column to export.", parent=dlg)
                    return

            # compute date range params
            s_dt, e_dt = compute_date_range()

            # ask for file path
            win.grab_release()
            fpath = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")], parent=win)
            win.grab_set()
            if not fpath:
                return

            try:
                conn = get_connection()
                cur = conn.cursor(dictionary=True)

                # --- SINGLE USER detailed export
                if selected_user["id"]:
                    uid = selected_user["id"]
                    q = """
                        SELECT t.type, i.name AS item_name, i.category, t.quantity, t.status,
                               t.created_at, t.updated_at AS approved_at, t.release_time, t.return_time
                        FROM transactions t
                        JOIN items i ON t.item_id = i.id
                        WHERE t.user_id = %s
                    """
                    params = [uid]
                    if s_dt and e_dt:
                        q += " AND t.created_at BETWEEN %s AND %s"
                        params.extend([s_dt, e_dt])
                    q += " ORDER BY t.created_at DESC"
                    cur.execute(q, tuple(params))
                    rows = cur.fetchall()
                    header = ["type", "item_name", "category", "quantity", "status", "created_at", "approved_at", "release_time", "return_time"]
                    with open(fpath, "w", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerow(header)
                        for r in rows:
                            writer.writerow([
                                r.get("type"), r.get("item_name"), r.get("category"),
                                r.get("quantity"), r.get("status"),
                                r.get("created_at"), r.get("approved_at"),
                                r.get("release_time"), r.get("return_time")
                            ])

                # --- ALL USERS combined detailed export
                elif select_all_var.get():
                    q = """
                        SELECT COALESCE(u.name, a.name) AS username, COALESCE(u.role, a.role) AS role,
                               t.type, i.name AS item_name, i.category, t.quantity, t.status,
                               t.created_at, t.updated_at AS approved_at, t.release_time, t.return_time
                        FROM transactions t
                        LEFT JOIN users u ON t.user_id = u.id
                        LEFT JOIN archived_users a ON t.user_id = a.id
                        LEFT JOIN items i ON t.item_id = i.id
                        WHERE 1=1
                    """
                    params = []
                    if s_dt and e_dt:
                        q += " AND t.created_at BETWEEN %s AND %s"
                        params.extend([s_dt, e_dt])
                    q += " ORDER BY COALESCE(u.name, a.name), t.created_at DESC"
                    cur.execute(q, tuple(params))
                    rows = cur.fetchall()
                    header = ["username", "role", "type", "item_name", "category", "quantity", "status", "created_at", "approved_at", "release_time", "return_time"]
                    with open(fpath, "w", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerow(header)
                        for r in rows:
                            writer.writerow([
                                r.get("username"), r.get("role"),
                                r.get("type"), r.get("item_name"), r.get("category"),
                                r.get("quantity"), r.get("status"),
                                r.get("created_at"), r.get("approved_at"),
                                r.get("release_time"), r.get("return_time")
                            ])

                # --- GROUPED export (tree contents)
                else:
                    chosen_cols = [c for c in available if var_map[c].get()]
                    mapping = {"Username": 0, "Role": 1, "Borrowed": 2, "Released": 3, "Returned": 4, "Reserved": 5, "Total": 6}
                    with open(fpath, "w", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerow(chosen_cols)
                        for iid in tree.get_children():
                            vals = tree.item(iid, "values")
                            row = [vals[mapping[c]] for c in chosen_cols]
                            writer.writerow(row)

                conn.commit()
                cur.close()
                conn.close()
                messagebox.showinfo("Export Complete", f"CSV exported to:\n{fpath}", parent=dlg)
                dlg.grab_release()
                dlg.destroy()

            except Exception as e:
                try:
                    cur.close()
                    conn.close()
                except:
                    pass
                messagebox.showerror("Export Failed", f"Unable to export CSV: {e}", parent=dlg)

        def on_cancel():
            dlg.grab_release()
            dlg.destroy()

        btn_frame = tk.Frame(dlg, bg="#ecf0f1")
        btn_frame.pack(side="bottom", pady=18)

        inner = tk.Frame(btn_frame, bg="#ecf0f1")
        inner.pack()

        tk.Button(inner, text="Export CSV", width=14, command=on_ok, bg="#800000", fg="white",
                  font=("Arial", 11, "bold")).pack(side="left", padx=10)
        tk.Button(inner, text="Cancel", width=14, command=on_cancel,
                  font=("Arial", 11)).pack(side="left", padx=10)

        dlg.wait_window()


    # initial load
    load_grouped()


# Clean top-level history report window with graph summary.
def open_history_report(root, user_id=None, user_type="user"):
    win = tk.Toplevel(root)
    win.title("Transaction History Report")
    win.attributes("-fullscreen", True)
    win.configure(bg="#f7e8f5")
    win.transient(root)
    win.grab_set()
    win.focus_set()

    primary = "#800000"
    accent = "#0b4bff"
    bg = "#f7e8f5"
    panel = "#fff7ff"
    text = "#1f1722"
    muted = "#6f6474"

    style = ttk.Style(win)
    style.theme_use("default")
    style.configure("Report.Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=text, rowheight=32, font=("Arial", 10), borderwidth=0)
    style.configure("Report.Treeview.Heading", background="#f4dcff", foreground=text, font=("Arial", 10, "bold"), relief="flat")
    style.map("Report.Treeview", background=[("selected", "#d9c7ff")], foreground=[("selected", text)])

    topbar = tk.Frame(win, bg=bg, height=76)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text="Transaction History Report", bg=bg, fg=text, font=("Arial", 24, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Button(topbar, text="Close", bg=primary, fg="white", font=("Arial", 12, "bold"), relief="flat", padx=24, pady=8, command=win.destroy).pack(side="right", padx=24)

    control_frame = tk.Frame(win, bg=bg)
    control_frame.pack(fill="x", padx=24, pady=(0, 10))
    search_box = tk.Frame(control_frame, bg="#ffffff", highlightbackground="#d8b9e4", highlightthickness=1)
    search_box.pack(side="left", fill="x", expand=True)
    tk.Label(search_box, text="Search User", bg="#ffffff", fg=muted, font=("Arial", 12, "bold")).pack(side="left", padx=(14, 8), pady=10)
    search_var = tk.StringVar()
    search_entry = tk.Entry(search_box, textvariable=search_var, font=("Arial", 13), relief="flat", bg="#ffffff", fg=text)
    search_entry.pack(side="left", fill="x", expand=True, padx=(0, 14), pady=10)
    show_arch_var = tk.BooleanVar(value=True)
    tk.Checkbutton(control_frame, text="Show Archived Users", variable=show_arch_var, bg=bg, fg=text, selectcolor=panel, font=("Arial", 11, "bold"), command=lambda: load_grouped()).pack(side="left", padx=12)
    tk.Button(control_frame, text="Reset", bg=primary, fg="white", font=("Arial", 12, "bold"), relief="flat", padx=18, pady=9, command=lambda: (search_var.set(""), load_grouped())).pack(side="left", padx=5)
    tk.Button(control_frame, text="Export CSV", bg=primary, fg="white", font=("Arial", 12, "bold"), relief="flat", padx=18, pady=9, command=lambda: export_to_csv()).pack(side="left", padx=5)

    table_frame = tk.Frame(win, bg=panel, highlightbackground="#d8b9e4", highlightthickness=1)
    table_frame.pack(fill="both", expand=True, padx=24, pady=(0, 10))
    cols = ("Username", "Role", "Borrowed", "Released", "Returned", "Reserved", "Total")
    tree = ttk.Treeview(table_frame, columns=cols, show="headings", style="Report.Treeview")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=160, anchor="center")
    tree.pack(side="left", fill="both", expand=True, padx=14, pady=14)
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y", pady=14)

    summary_frame = tk.Frame(win, bg=panel, highlightbackground="#d8b9e4", highlightthickness=1)
    summary_frame.pack(fill="x", padx=24, pady=(0, 14))
    summary_canvas = tk.Canvas(summary_frame, height=120, bg=panel, highlightthickness=0)
    summary_canvas.pack(fill="x", expand=True, padx=12, pady=8)

    def draw_summary_graph(total_users, total_tx, borrowed, released, returned, reserved):
        summary_canvas.delete("all")
        width = max(summary_canvas.winfo_width(), 900)
        summary_canvas.create_text(24, 22, text=f"Summary   Users: {total_users}   Transactions: {total_tx}", anchor="w", fill=text, font=("Arial", 13, "bold"))
        data = [("Borrowed", borrowed, accent), ("Released", released, "#2fbf71"), ("Returned", returned, "#ff5a1f"), ("Reserved", reserved, primary)]
        max_value = max([v for _, v, _ in data] + [1])
        label_w = 88
        bar_w = max(width - 230, 260)
        y = 46
        for label, value, color in data:
            summary_canvas.create_text(24, y + 8, text=label, anchor="w", fill=text, font=("Arial", 10, "bold"))
            summary_canvas.create_rectangle(24 + label_w, y, 24 + label_w + bar_w, y + 16, fill="#ead7ef", outline="")
            fill_w = max(4, int(bar_w * (value / max_value))) if value else 0
            if fill_w:
                summary_canvas.create_rectangle(24 + label_w, y, 24 + label_w + fill_w, y + 16, fill=color, outline="")
            summary_canvas.create_text(24 + label_w + bar_w + 14, y + 8, text=str(value), anchor="w", fill=text, font=("Arial", 10, "bold"))
            y += 18

    def load_grouped():
        for row in tree.get_children():
            tree.delete(row)
        conn = get_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.", parent=win)
            return
        cur = conn.cursor(dictionary=True)
        if show_arch_var.get():
            user_join = "LEFT JOIN users u ON t.user_id = u.id LEFT JOIN archived_users a ON t.user_id = a.id"
            username_expr = "COALESCE(u.name, a.name)"
            role_expr = "COALESCE(u.role, a.role)"
        else:
            user_join = "JOIN users u ON t.user_id = u.id"
            username_expr = "u.name"
            role_expr = "u.role"
        query = f"""
            SELECT {username_expr} AS username, {role_expr} AS role,
                   SUM(CASE WHEN t.type='borrow' THEN 1 ELSE 0 END) AS borrowed_count,
                   SUM(CASE WHEN t.status='released' THEN 1 ELSE 0 END) AS released_count,
                   SUM(CASE WHEN t.type='return' OR t.status='returned' THEN 1 ELSE 0 END) AS returned_count,
                   SUM(CASE WHEN t.type='reserve' THEN 1 ELSE 0 END) AS reserved_count,
                   COUNT(t.id) AS total_tx
            FROM transactions t
            {user_join}
            JOIN items i ON t.item_id = i.id
            GROUP BY username, role
            ORDER BY total_tx DESC, username ASC
        """
        try:
            cur.execute(query)
            rows = cur.fetchall()
        finally:
            cur.close()
            conn.close()
        q = search_var.get().lower().strip()
        totals = {"users": 0, "tx": 0, "borrowed": 0, "released": 0, "returned": 0, "reserved": 0}
        for r in rows:
            username = r["username"] or "-"
            role = r["role"] or "-"
            b = r["borrowed_count"] or 0
            rel = r["released_count"] or 0
            ret = r["returned_count"] or 0
            resv = r["reserved_count"] or 0
            tot = r["total_tx"] or 0
            combined = f"{username} {role} {b} {rel} {ret} {resv} {tot}".lower()
            if q in combined:
                tree.insert("", "end", values=(username, role, b, rel, ret, resv, tot))
                totals["users"] += 1
                totals["tx"] += tot
                totals["borrowed"] += b
                totals["released"] += rel
                totals["returned"] += ret
                totals["reserved"] += resv
        draw_summary_graph(totals["users"], totals["tx"], totals["borrowed"], totals["released"], totals["returned"], totals["reserved"])

    def export_to_csv():
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")], title="Export Transaction Report")
        if not file_path:
            return
        rows = [tree.item(i)["values"] for i in tree.get_children()]
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(cols)
            writer.writerows(rows)
        messagebox.showinfo("Export Successful", f"Report saved to:\n{file_path}", parent=win)

    search_entry.bind("<KeyRelease>", lambda _e: load_grouped())
    load_grouped()


def open_release_return_history_window(root, default_filter="All"):
    import csv
    from tkinter import filedialog

    win = tk.Toplevel(root)
    win.title("Released & Returned Items History")
    win.attributes("-fullscreen", True)
    win.configure(bg="#f7e8f5")
    win.transient(root)
    win.grab_set()
    win.focus_set()

    primary = "#800000"
    accent = "#0b4bff"
    bg = "#f7e8f5"
    sidebar_bg = "#fff1fb"
    panel = "#fff7ff"
    text = "#1f1722"
    muted = "#6f6474"

    style = ttk.Style(win)
    style.theme_use("default")
    style.configure("ReleaseHistory.Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=text, rowheight=32, font=("Arial", 10), borderwidth=0)
    style.configure("ReleaseHistory.Treeview.Heading", background="#f4dcff", foreground=text, font=("Arial", 10, "bold"), relief="flat")
    style.map("ReleaseHistory.Treeview", background=[("selected", "#d9c7ff")], foreground=[("selected", text)])

    shell = tk.Frame(win, bg=bg)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg=sidebar_bg, width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg=sidebar_bg)
    brand.pack(fill="x", pady=(28, 22), padx=22)
    tk.Label(brand, text="INVENTORY", bg=sidebar_bg, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=sidebar_bg, fg=accent, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="History", bg=sidebar_bg, fg="#111111", font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(6, 16))

    content = tk.Frame(shell, bg=bg)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=bg, height=88)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text="Released & Returned Items History", bg=bg, fg=text, font=("Arial", 24, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="Inventory Movement", bg="#ffffff", fg=text, font=("Arial", 12, "bold"), padx=22, pady=10).pack(side="right", padx=24)

    controls = tk.Frame(content, bg=bg)
    controls.pack(fill="x", padx=24, pady=(0, 12))

    search_box = tk.Frame(controls, bg="#ffffff", highlightbackground="#d8b9e4", highlightthickness=1)
    search_box.pack(side="left", fill="x", expand=True)
    tk.Label(search_box, text="Search", bg="#ffffff", fg=muted, font=("Arial", 12, "bold")).pack(side="left", padx=(14, 10), pady=10)
    search_var = tk.StringVar()
    search_entry = tk.Entry(search_box, textvariable=search_var, font=("Arial", 13), relief="flat", bg="#ffffff", fg=text)
    search_entry.pack(side="left", fill="x", expand=True, padx=(0, 14), pady=10)

    filter_var = tk.StringVar(value=default_filter)
    filter_menu = ttk.Combobox(controls, textvariable=filter_var, values=["All", "Released", "Returned"], state="readonly", width=16, font=("Arial", 12))
    filter_menu.pack(side="left", padx=(14, 0), ipady=7)

    nav_style = {
        "font": ("Arial", 15, "bold"),
        "width": 20,
        "height": 2,
        "relief": "flat",
        "bd": 0,
        "anchor": "w",
        "padx": 24,
        "activebackground": "#ead7ef",
        "activeforeground": accent,
    }

    tk.Button(sidebar, text="Search", bg=sidebar_bg, fg=text, command=lambda: load_history_data(search_var.get(), filter_var.get()), **nav_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Reset", bg=sidebar_bg, fg=text, command=lambda: reset_filters(), **nav_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Export CSV", bg=sidebar_bg, fg=text, command=lambda: export_to_csv(), **nav_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Print Summary", bg=sidebar_bg, fg=text, command=lambda: print_summary(), **nav_style).pack(fill="x", padx=20, pady=6)

    footer = tk.Frame(sidebar, bg=sidebar_bg)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Close", bg=primary, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=win.destroy).pack(fill="x")

    table_frame = tk.Frame(content, bg=panel, highlightbackground="#d8b9e4", highlightthickness=1)
    table_frame.pack(fill="both", expand=True, padx=24, pady=(0, 10))

    cols = ("User", "Role", "Item Name", "Quantity", "Type", "Status", "Updated At")
    tree = ttk.Treeview(table_frame, columns=cols, show="headings", style="ReleaseHistory.Treeview")
    widths = {
        "User": 170,
        "Role": 120,
        "Item Name": 220,
        "Quantity": 110,
        "Type": 130,
        "Status": 130,
        "Updated At": 190,
    }
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=widths[col], anchor="center")
    tree.pack(side="left", fill="both", expand=True, padx=14, pady=14)
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y", pady=14)

    summary_frame = tk.Frame(content, bg=panel, highlightbackground="#d8b9e4", highlightthickness=1)
    summary_frame.pack(fill="x", padx=24, pady=(0, 14))
    summary_canvas = tk.Canvas(summary_frame, height=116, bg=panel, highlightthickness=0)
    summary_canvas.pack(fill="x", expand=True, padx=12, pady=8)

    last_counts = {"released": 0, "returned": 0, "total": 0}

    def draw_summary_graph(released_count, returned_count):
        summary_canvas.delete("all")
        width = max(summary_canvas.winfo_width(), 800)
        total = released_count + returned_count
        summary_canvas.create_text(24, 22, text=f"Summary   Released: {released_count}   Returned: {returned_count}   Total: {total}", anchor="w", fill=text, font=("Arial", 13, "bold"))
        data = [("Released", released_count, "#2fbf71"), ("Returned", returned_count, "#ff5a1f")]
        max_value = max(released_count, returned_count, 1)
        label_w = 88
        bar_w = max(width - 230, 260)
        y = 52
        for label, value, color in data:
            summary_canvas.create_text(24, y + 9, text=label, anchor="w", fill=text, font=("Arial", 10, "bold"))
            summary_canvas.create_rectangle(24 + label_w, y, 24 + label_w + bar_w, y + 18, fill="#ead7ef", outline="")
            fill_w = int(bar_w * (value / max_value)) if value else 0
            if fill_w:
                summary_canvas.create_rectangle(24 + label_w, y, 24 + label_w + fill_w, y + 18, fill=color, outline="")
            summary_canvas.create_text(24 + label_w + bar_w + 14, y + 9, text=str(value), anchor="w", fill=text, font=("Arial", 10, "bold"))
            y += 26

    def load_history_data(search_text="", category="All"):
        for row in tree.get_children():
            tree.delete(row)

        conn = get_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.", parent=win)
            return

        cur = conn.cursor(dictionary=True)
        query = """
            SELECT
                COALESCE(u.name, a.name) AS username,
                COALESCE(u.role, a.role) AS role,
                i.name AS item_name,
                t.quantity,
                t.type,
                t.status,
                COALESCE(t.updated_at, t.created_at) AS updated_at
            FROM transactions t
            LEFT JOIN users u ON t.user_id = u.id
            LEFT JOIN archived_users a ON t.user_id = a.id
            JOIN items i ON t.item_id = i.id
            WHERE t.status IN ('released', 'returned')
        """
        params = []
        if category == "Released":
            query += " AND t.status=%s"
            params.append("released")
        elif category == "Returned":
            query += " AND t.status=%s"
            params.append("returned")
        query += " ORDER BY COALESCE(t.updated_at, t.created_at) DESC"

        try:
            cur.execute(query, tuple(params))
            rows = cur.fetchall()
        finally:
            cur.close()
            conn.close()

        st = (search_text or "").strip().lower()
        released_count = 0
        returned_count = 0

        for row in rows:
            username = row["username"] or "-"
            role = row["role"] or "-"
            item = row["item_name"] or "-"
            qty = row["quantity"] or 0
            tx_type = row["type"] or "-"
            status = row["status"] or "-"
            updated = row["updated_at"] or "-"
            searchable = f"{username} {role} {item} {qty} {tx_type} {status} {updated}".lower()
            if st and st not in searchable:
                continue
            tree.insert("", "end", values=(username, role, item, qty, tx_type, status, updated))
            if status == "released":
                released_count += 1
            elif status == "returned":
                returned_count += 1

        last_counts["released"] = released_count
        last_counts["returned"] = returned_count
        last_counts["total"] = released_count + returned_count
        draw_summary_graph(released_count, returned_count)

    def reset_filters():
        search_var.set("")
        filter_var.set("All")
        load_history_data("", "All")

    def export_to_csv():
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")], title="Export Released & Returned History")
        if not file_path:
            return
        rows = [tree.item(item_id)["values"] for item_id in tree.get_children()]
        with open(file_path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(cols)
            writer.writerows(rows)
        messagebox.showinfo("Export Successful", f"History saved to:\n{file_path}", parent=win)

    def print_summary():
        messagebox.showinfo(
            "Summary",
            f"Released: {last_counts['released']}\nReturned: {last_counts['returned']}\nTotal: {last_counts['total']}",
            parent=win,
        )

    search_entry.bind("<KeyRelease>", lambda _event: load_history_data(search_var.get(), filter_var.get()))
    filter_menu.bind("<<ComboboxSelected>>", lambda _event: load_history_data(search_var.get(), filter_var.get()))
    summary_canvas.bind("<Configure>", lambda _event: draw_summary_graph(last_counts["released"], last_counts["returned"]))
    load_history_data("", default_filter)


# Sidebar version of the transaction report. Defined last so it is the active report window.
def open_history_report(root, user_id=None, user_type="user"):
    win = tk.Toplevel(root)
    win.title("Transaction History Report")
    win.attributes("-fullscreen", True)
    win.configure(bg="#f7e8f5")
    win.transient(root)
    win.grab_set()
    win.focus_set()

    primary = "#800000"
    accent = "#0b4bff"
    bg = "#f7e8f5"
    panel = "#fff7ff"
    text = "#1f1722"
    muted = "#6f6474"

    style = ttk.Style(win)
    style.theme_use("default")
    style.configure("Report.Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=text, rowheight=32, font=("Arial", 10), borderwidth=0)
    style.configure("Report.Treeview.Heading", background="#f4dcff", foreground=text, font=("Arial", 10, "bold"), relief="flat")
    style.map("Report.Treeview", background=[("selected", "#d9c7ff")], foreground=[("selected", text)])

    shell = tk.Frame(win, bg=bg)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg="#fff1fb", width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg="#fff1fb")
    brand.pack(fill="x", pady=(28, 24), padx=22)
    tk.Label(brand, text="INVENTORY", bg="#fff1fb", fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg="#fff1fb", fg=accent, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="Report", bg="#fff1fb", fg=accent, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(8, 18))

    nav_style = {"font": ("Arial", 15, "bold"), "width": 20, "height": 2, "relief": "flat", "bd": 0, "anchor": "w", "padx": 24, "activebackground": "#ead7ef", "activeforeground": accent}

    content = tk.Frame(shell, bg=bg)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=bg, height=76)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text="Transaction History Report", bg=bg, fg=text, font=("Arial", 24, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="Summary Graph", bg="#ffffff", fg=text, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    control_frame = tk.Frame(content, bg=bg)
    control_frame.pack(fill="x", padx=24, pady=(0, 10))
    search_box = tk.Frame(control_frame, bg="#ffffff", highlightbackground="#d8b9e4", highlightthickness=1)
    search_box.pack(side="left", fill="x", expand=True)
    tk.Label(search_box, text="Search User", bg="#ffffff", fg=muted, font=("Arial", 12, "bold")).pack(side="left", padx=(14, 8), pady=10)
    search_var = tk.StringVar()
    search_entry = tk.Entry(search_box, textvariable=search_var, font=("Arial", 13), relief="flat", bg="#ffffff", fg=text)
    search_entry.pack(side="left", fill="x", expand=True, padx=(0, 14), pady=10)

    show_arch_var = tk.BooleanVar(value=True)

    tk.Button(sidebar, text="Reset", bg="#fff1fb", fg=text, command=lambda: (search_var.set(""), load_grouped()), **nav_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Export CSV", bg="#fff1fb", fg=text, command=lambda: export_to_csv(), **nav_style).pack(fill="x", padx=20, pady=6)
    tk.Checkbutton(sidebar, text="Show Archived", variable=show_arch_var, bg="#fff1fb", fg=text, selectcolor="#fff1fb", activebackground="#fff1fb", font=("Arial", 13, "bold"), anchor="w", padx=30, pady=14, command=lambda: load_grouped()).pack(fill="x", padx=20, pady=6)

    footer = tk.Frame(sidebar, bg="#fff1fb")
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Close", bg=primary, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=win.destroy).pack(fill="x")

    table_frame = tk.Frame(content, bg=panel, highlightbackground="#d8b9e4", highlightthickness=1)
    table_frame.pack(fill="both", expand=True, padx=24, pady=(0, 10))
    cols = ("Username", "Role", "Borrowed", "Released", "Returned", "Reserved", "Total")
    tree = ttk.Treeview(table_frame, columns=cols, show="headings", style="Report.Treeview")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=160, anchor="center")
    tree.pack(side="left", fill="both", expand=True, padx=14, pady=14)
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y", pady=14)

    summary_frame = tk.Frame(content, bg=panel, highlightbackground="#d8b9e4", highlightthickness=1)
    summary_frame.pack(fill="x", padx=24, pady=(0, 14))
    summary_canvas = tk.Canvas(summary_frame, height=120, bg=panel, highlightthickness=0)
    summary_canvas.pack(fill="x", expand=True, padx=12, pady=8)

    def draw_summary_graph(total_users, total_tx, borrowed, released, returned, reserved):
        summary_canvas.delete("all")
        width = max(summary_canvas.winfo_width(), 900)
        summary_canvas.create_text(24, 22, text=f"Summary   Users: {total_users}   Transactions: {total_tx}", anchor="w", fill=text, font=("Arial", 13, "bold"))
        data = [("Borrowed", borrowed, accent), ("Released", released, "#2fbf71"), ("Returned", returned, "#ff5a1f"), ("Reserved", reserved, primary)]
        max_value = max([v for _, v, _ in data] + [1])
        label_w = 88
        bar_w = max(width - 230, 260)
        y = 46
        for label, value, color in data:
            summary_canvas.create_text(24, y + 8, text=label, anchor="w", fill=text, font=("Arial", 10, "bold"))
            summary_canvas.create_rectangle(24 + label_w, y, 24 + label_w + bar_w, y + 16, fill="#ead7ef", outline="")
            fill_w = max(4, int(bar_w * (value / max_value))) if value else 0
            if fill_w:
                summary_canvas.create_rectangle(24 + label_w, y, 24 + label_w + fill_w, y + 16, fill=color, outline="")
            summary_canvas.create_text(24 + label_w + bar_w + 14, y + 8, text=str(value), anchor="w", fill=text, font=("Arial", 10, "bold"))
            y += 18

    def load_grouped():
        for row in tree.get_children():
            tree.delete(row)
        conn = get_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.", parent=win)
            return
        cur = conn.cursor(dictionary=True)
        if show_arch_var.get():
            user_join = "LEFT JOIN users u ON t.user_id = u.id LEFT JOIN archived_users a ON t.user_id = a.id"
            username_expr = "COALESCE(u.name, a.name)"
            role_expr = "COALESCE(u.role, a.role)"
        else:
            user_join = "JOIN users u ON t.user_id = u.id"
            username_expr = "u.name"
            role_expr = "u.role"
        query = f"""
            SELECT {username_expr} AS username, {role_expr} AS role,
                   SUM(CASE WHEN t.type='borrow' THEN 1 ELSE 0 END) AS borrowed_count,
                   SUM(CASE WHEN t.status='released' THEN 1 ELSE 0 END) AS released_count,
                   SUM(CASE WHEN t.type='return' OR t.status='returned' THEN 1 ELSE 0 END) AS returned_count,
                   SUM(CASE WHEN t.type='reserve' THEN 1 ELSE 0 END) AS reserved_count,
                   COUNT(t.id) AS total_tx
            FROM transactions t
            {user_join}
            JOIN items i ON t.item_id = i.id
            GROUP BY username, role
            ORDER BY total_tx DESC, username ASC
        """
        try:
            cur.execute(query)
            rows = cur.fetchall()
        finally:
            cur.close()
            conn.close()
        q = search_var.get().lower().strip()
        totals = {"users": 0, "tx": 0, "borrowed": 0, "released": 0, "returned": 0, "reserved": 0}
        for r in rows:
            username = r["username"] or "-"
            role = r["role"] or "-"
            b = r["borrowed_count"] or 0
            rel = r["released_count"] or 0
            ret = r["returned_count"] or 0
            resv = r["reserved_count"] or 0
            tot = r["total_tx"] or 0
            combined = f"{username} {role} {b} {rel} {ret} {resv} {tot}".lower()
            if q in combined:
                tree.insert("", "end", values=(username, role, b, rel, ret, resv, tot))
                totals["users"] += 1
                totals["tx"] += tot
                totals["borrowed"] += b
                totals["released"] += rel
                totals["returned"] += ret
                totals["reserved"] += resv
        draw_summary_graph(totals["users"], totals["tx"], totals["borrowed"], totals["released"], totals["returned"], totals["reserved"])

    def export_to_csv():
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")], title="Export Transaction Report")
        if not file_path:
            return
        rows = [tree.item(i)["values"] for i in tree.get_children()]
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(cols)
            writer.writerows(rows)
        messagebox.showinfo("Export Successful", f"Report saved to:\n{file_path}", parent=win)

    search_entry.bind("<KeyRelease>", lambda _e: load_grouped())
    load_grouped()
