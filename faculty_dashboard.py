import os
import sys
import subprocess
from tkinter import messagebox
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import ttk
from db import get_connection
import datetime
from tkinter import simpledialog
from user_dashboard import open_cart_window
from tree_refresh import sync_treeview

def create_quantity_stepper(parent, variable, maximum, command=None, bg="#ffffff"):
    maximum = max(1, int(maximum or 1))
    variable.set(str(max(1, min(int(variable.get() or 1), maximum))))

    frame = tk.Frame(parent, bg=bg)

    def change(delta):
        current = int(variable.get() or 1)
        variable.set(str(max(1, min(maximum, current + delta))))
        if command:
            command()

    btn_style = {
        "font": ("Arial", 18, "bold"),
        "width": 3,
        "height": 1,
        "relief": "flat",
        "bd": 0,
        "cursor": "hand2",
    }
    tk.Button(frame, text="-", bg="#f4dcff", fg="#800000", command=lambda: change(-1), **btn_style).pack(side="left")
    tk.Label(frame, textvariable=variable, bg="#ffffff", fg="#1f1722",
             font=("Arial", 16, "bold"), width=4, relief="solid", bd=1).pack(side="left", padx=8, ipady=7)
    tk.Button(frame, text="+", bg="#d9c7ff", fg="#800000", command=lambda: change(1), **btn_style).pack(side="left")
    return frame

def get_unread_count(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT COUNT(*) FROM notifications
        WHERE user_id=%s AND status='unread'
    """, (user_id,))
    count = cur.fetchone()[0]
    cur.close()
    conn.close()
    return count


def open_notifications_window(root, user_id):
    win = tk.Toplevel(root)
    win.title("Notifications")
    win.geometry("600x500")
    win.configure(bg="#ecf0f1")

    tk.Label(win, text="📢 Notifications", font=("Arial", 20, "bold"),
             bg="#ecf0f1", fg="#800000").pack(pady=10)

    # TABLE
    cols = ("message", "created")
    tree = ttk.Treeview(win, columns=cols, show="headings")
    tree.heading("message", text="Message")
    tree.heading("created", text="Date")

    tree.column("message", width=400)
    tree.column("created", width=150)

    tree.pack(fill="both", expand=True, padx=10, pady=10)

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT message, created_at 
        FROM notifications 
        WHERE user_id=%s 
        ORDER BY created_at DESC
    """, (user_id,))

    for row in cur.fetchall():
        tree.insert("", "end",
                    values=(row["message"], row["created_at"].strftime("%Y-%m-%d %H:%M:%S")))

    # Mark all as read now
    cur.execute("""
        UPDATE notifications
        SET status='read'
        WHERE user_id=%s AND status='unread'
    """, (user_id,))
    conn.commit()

    cur.close()
    conn.close()

def logout_and_return(win):
    """Close the dashboard and return to the existing fullscreen login window."""
    root = win.master
    win.destroy()
    if root and root.winfo_exists():
        root.deiconify()
        root.attributes("-fullscreen", True)
        root.lift()
        root.focus_force()


# ---------------- FACULTY DASHBOARD ---------------- #
def open_faculty_dashboard(root, user):
    win = tk.Toplevel(root)
    win.title("Faculty Dashboard")
    win.attributes("-fullscreen", True)
    win.lift()
    win.focus_force()
    win.configure(bg="#ecf0f1")

    tk.Label(
        win, text=f"Welcome, {user['name']} (Faculty)",
        font=("Arial", 28, "bold"),
        bg="#800000", fg="white", pady=20
    ).pack(fill="x")
    # =============================
    # 🔔 NOTIFICATION BELL BUTTON
    # =============================
    def refresh_bell():
        count = get_unread_count(user["id"])
        if count > 0:
            bell_btn.config(text=f"🔔 ({count})")
        else:
            bell_btn.config(text="🔔")

    bell_btn = tk.Button(
        win,
        text="🔔",
        font=("Segoe UI", 20, "bold"),
        bg="#800000",
        fg="white",
        bd=0,
        activebackground="#800000",
        highlightthickness=0,
        command=lambda: (open_notifications_window(win, user["id"]), refresh_bell())
    )
    bell_btn.place(relx=0.95, y=10, anchor="ne")

    refresh_bell()


    frame = tk.Frame(win, bg="#ecf0f1")
    frame.pack(expand=True)

    btn_style = {"font": ("Arial", 22, "bold"), "width": 25, "height": 2, "relief": "flat", "bd": 0}

    tk.Button(frame, text="📦 Borrow Items", bg="#800000", fg="white",
              command=lambda: open_borrow_items(win, user), **btn_style).pack(pady=20)

    tk.Button(frame, text="↩ Return Items", bg="#800000", fg="white",
              command=lambda: open_return_items(win, user), **btn_style).pack(pady=20)

    tk.Button(frame, text="📦 Reserve Items", bg="#800000", fg="white",
    command=lambda: open_reserve_items(win, user), **btn_style).pack(pady=20)

    tk.Button(frame, text="🛒 My Cart", bg="#800000", fg="white",
              command=lambda: open_cart_window(win, user), **btn_style).pack(pady=20)
    
    tk.Button(frame, text="📑 History", bg="#800000", fg="white",
              command=lambda: open_history(win, user), **btn_style).pack(pady=20)

    tk.Button(frame, text="🚪 Logout", bg="#800000", fg="white",
             command=lambda: logout_and_return(win), **btn_style).pack(pady=20)    

    win.bind("<Escape>", lambda e: win.destroy())


# ---------------- BORROW ITEMS (same as user) ---------------- #
def open_borrow_items(root, user):
    from user_dashboard import open_borrow_items
    open_borrow_items(root, user)


# ---------------- MY CART (same as user) ---------------- #
def open_cart(root, user):
    from user_dashboard import open_cart_window
    open_cart(root, user)


# ---------------- RETURN ITEMS (same as user) ---------------- #
def open_return_items(root, user):
    from user_dashboard import open_return_items
    open_return_items(root, user)


# ---------------- HISTORY (Borrow + Return + Reserve) ---------------- #
def open_history(root, user):
    hist_win = tk.Toplevel(root)
    hist_win.title("History")
    hist_win.attributes("-fullscreen", True)
    hist_win.configure(bg="#ecf0f1")

    tk.Label(
        hist_win, text=f"History - {user['name']}",
        font=("Arial", 24, "bold"),
        bg="#800000", fg="white", pady=15
    ).pack(fill="x")

    # Main container
    main_frame = tk.Frame(hist_win, bg="#ecf0f1")
    main_frame.pack(fill="both", expand=True)

    notebook = ttk.Notebook(main_frame)
    notebook.pack(fill="both", expand=True, padx=20, pady=20)

    cols = ("id", "item", "status", "created_at")

    # ---------------- Borrow History ----------------
    borrow_frame = tk.Frame(notebook, bg="#ecf0f1")
    notebook.add(borrow_frame, text="Borrow History")

    borrow_tree = ttk.Treeview(borrow_frame, columns=cols, show="headings", height=20)
    for col in cols:
        borrow_tree.heading(col, text=col.capitalize())
        borrow_tree.column(col, width=250, anchor="center")
    borrow_tree.pack(fill="both", expand=True, padx=10, pady=10)
    
    def load_borrow_history():
        for row in borrow_tree.get_children():
            borrow_tree.delete(row)
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.id, i.name, t.status, t.created_at
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s AND t.type='borrow'
            ORDER BY t.created_at DESC
        """, (user["id"],))
        for r in cursor.fetchall():
            borrow_tree.insert("", "end", values=(r["id"], r["name"], r["status"], r["created_at"]))
        cursor.close()
        conn.close()
    load_borrow_history()


    # ---------------- Return History ----------------
    return_frame = tk.Frame(notebook, bg="#ecf0f1")
    notebook.add(return_frame, text="Return History")

    return_tree = ttk.Treeview(return_frame, columns=cols, show="headings", height=20)
    for col in cols:
        return_tree.heading(col, text=col.capitalize())
        return_tree.column(col, width=250, anchor="center")
    return_tree.pack(fill="both", expand=True, padx=10, pady=10)

    def load_return_history():
        for row in return_tree.get_children():
            return_tree.delete(row)
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.id, i.name, t.status, t.created_at
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s AND t.type='return'
            ORDER BY t.created_at DESC
        """, (user["id"],))
        for r in cursor.fetchall():
            return_tree.insert("", "end", values=(r["id"], r["name"], r["status"], r["created_at"]))
        cursor.close()
        conn.close()
    load_return_history()


    # ---------------- Reserve History ----------------
    reserve_frame = tk.Frame(notebook, bg="#ecf0f1")
    notebook.add(reserve_frame, text="Reserve History")

    # ✅ Added reserve_date and reserve_time columns
    cols = ("id", "item", "status", "created_at", "reserve_date", "reserve_time")

    reserve_tree = ttk.Treeview(reserve_frame, columns=cols, show="headings", height=20)
    for col in cols:
        reserve_tree.heading(col, text=col.replace("_", " ").title())
        reserve_tree.column(col, width=200, anchor="center")
    reserve_tree.pack(fill="both", expand=True, padx=10, pady=10)

    def load_reserve_history():
        for row in reserve_tree.get_children():
            reserve_tree.delete(row)

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.id, i.name, t.status, t.created_at, t.reserve_date, t.reserve_time
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s AND t.type='reserve'
            ORDER BY t.created_at DESC
        """, (user["id"],))

        for r in cursor.fetchall():
            reserve_tree.insert("", "end", values=(
                r["id"],
                r["name"],
                r["status"],
                r["created_at"],
                r["reserve_date"].strftime("%b %d, %Y") if r["reserve_date"] else "—",
                (datetime.datetime.strptime(str(r["reserve_time"])[:-3], "%H:%M").strftime("%I:%M %p")
                if r["reserve_time"] else "—")
            ))

        cursor.close()
        conn.close()

    load_reserve_history()

    # ---------------- Back Button (always visible at bottom) ----------------
    bottom_frame = tk.Frame(hist_win, bg="#ecf0f1")
    bottom_frame.pack(fill="x", side="bottom", pady=15)

    def go_back():
        hist_win.destroy()
        if root and root.winfo_exists():
            root.deiconify()
            root.lift()
        else:
            open_faculty_dashboard(root, user)  # reopen faculty dashboard

    tk.Button(bottom_frame, text="⬅ Back", bg="#800000", fg="white",
              font=("Arial", 14, "bold"), width=20,
              command=go_back).pack()


# ---------------- RESERVE ITEMS (faculty only) ---------------- #
def open_reserve_items(win, faculty):
    parent_win = win if win and win.winfo_exists() else None
    reserve_win = tk.Toplevel(parent_win)
    reserve_win.title("Reserve Items")
    reserve_win.attributes("-fullscreen", True)
    reserve_win.lift()
    reserve_win.focus_force()
    reserve_win.configure(bg="#f4f6f7")

    # ======= HEADER =======
    header = tk.Frame(reserve_win, bg="#800000")
    header.pack(fill="x")

    tk.Label(
        header, text="📦 Select Items to Reserve",
        font=("Segoe UI", 26, "bold"),
        bg="#800000", fg="white", pady=15
    ).pack(side="left", padx=30)


    # ======= SCROLLABLE ITEM GRID =======
    canvas = tk.Canvas(reserve_win, bg="#f4f6f7", highlightthickness=0)
    scrollbar = ttk.Scrollbar(reserve_win, orient="vertical", command=canvas.yview)
    store_frame = tk.Frame(canvas, bg="#f4f6f7")
    canvas.create_window((0, 0), window=store_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    store_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    selected = []
    def reserve_selected():
        chosen = [i for i in selected if i["selected"]]
        if not chosen:
            messagebox.showwarning("No Selection", "Please select at least one item.", parent=reserve_win)
            return

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        added = 0
        try:
            for i in chosen:
                cursor.execute("""
                    SELECT id FROM items
                    WHERE name=%s AND status IN ('available','partially_reserved')
                    LIMIT %s
                """, (i["name"], int(i["qty"].get())))
                ids = cursor.fetchall()
                for row in ids:
                    item_id = row[0] if isinstance(row, tuple) else row.get("id")
                    cursor.execute("""
                        INSERT INTO reserve_cart (user_id, item_id, quantity, added_at)
                        VALUES (%s, %s, %s, NOW())
                    """, (faculty["id"], i["item_id"], int(i["qty"].get())))
                    added += 1
            conn.commit()
            messagebox.showinfo("Success", f"{added} item(s) added to Reserve Cart!", parent=reserve_win)
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to add items: {e}", parent=reserve_win)
        finally:
            cursor.close()
            conn.close()

    last_items_snapshot = {"value": None}

    # ======= LOAD ITEMS FUNCTION =======
    def load_items():
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                MIN(id) AS item_id,
                name,
                category,
                SUM(stock) AS stock,
                MIN(image_path) AS image_path
            FROM items
            WHERE status IN ('available', 'partially_reserved')
            GROUP BY name, category
            ORDER BY name ASC;
        """)
        items = cursor.fetchall()
        cursor.close()
        conn.close()

        snapshot = tuple(
            (item["item_id"], item["name"], item["category"], int(item["stock"] or 0), item.get("image_path"))
            for item in items
        )
        if snapshot == last_items_snapshot["value"]:
            return
        last_items_snapshot["value"] = snapshot

        for widget in store_frame.winfo_children():
            widget.destroy()

        if not items:
            tk.Label(
                store_frame,
                text="No items available for reservation.",
                font=("Segoe UI", 16, "italic"),
                bg="#f4f6f7",
                fg="#7f8c8d"
            ).pack(pady=50)
            return

        cols = 4
        for idx, item in enumerate(items):
            # ✅ Check stock availability
            has_stock = item["stock"] > 0
            card_color = "white" if has_stock else "#dcdde1"

            # 🪧 Card layout
            card = tk.Frame(
                store_frame,
                bg=card_color,
                bd=0,
                relief="solid",
                padx=10,
                pady=12,
                highlightthickness=2,
                highlightbackground="#dcdde1"
            )
            card.grid(row=idx // cols, column=idx % cols, padx=15, pady=15)

            # 🖼 Load image
            img_path = os.path.join("images", item.get("image_path") or "default.png")
            try:
                img = Image.open(img_path).resize((120, 120))
                photo = ImageTk.PhotoImage(img)
            except Exception:
                photo = ImageTk.PhotoImage(Image.new("RGB", (120, 120), "gray"))

            img_label = tk.Label(card, image=photo, bg=card_color)
            img_label.image = photo
            img_label.pack(pady=5)

            # 🧾 Item name and stock info
            tk.Label(
                card,
                text=item["name"],
                font=("Segoe UI", 13, "bold"),
                bg=card_color,
                fg="#800000" if has_stock else "#7f8c8d"
            ).pack()

            if not has_stock:
                tk.Label(
                    card,
                    text="Out of Stock",
                    font=("Segoe UI", 10, "italic"),
                    bg=card_color,
                    fg="#800000"
                ).pack(pady=2)

            tk.Label(
                card,
                text=f"Stock: {int(item['stock'])}",
                font=("Segoe UI", 10),
                bg=card_color,
                fg="#000000"
            ).pack(pady=2)

            # 🧩 Disable interaction if no stock
            if not has_stock:
                card.bind(
                    "<Button-1>",
                    lambda e: messagebox.showwarning("Out of Stock", "This item is not available for reservation!")
                )
                continue

            # Quantity selector
            qty_var = tk.IntVar(value=1)
            create_quantity_stepper(card, qty_var, int(item["stock"]), bg=card_color).pack(pady=4)

            # ====== Toggle Select Function ======
            selected_state = {"selected": False}

            def toggle_select(event=None, c=None, i=None, q=None, item_id=None, state=None):
                if not state["selected"]:
                    # ✅ Highlight green border when selected
                    c.config(highlightbackground="#510400", highlightcolor="#510400", highlightthickness=4)
                    state["selected"] = True

                    # ✅ Add item with full data
                    selected.append({
                        "name": i,
                        "qty": q,
                        "selected": True,
                        "item_id": item_id
                    })
                else:
                    # ❌ Revert to gray border when unselected
                    c.config(highlightbackground="#dcdde1", highlightcolor="#dcdde1", highlightthickness=2)
                    state["selected"] = False

                    # ✅ Remove deselected item
                    for s in list(selected):
                        if s["name"] == i:
                            selected.remove(s)

            # ✅ Bind selection events
            card.bind(
                "<Button-1>",
                lambda e, c=card, i=item["name"], q=qty_var, iid=item["item_id"], s=selected_state:
                toggle_select(e, c, i, q, iid, s)
            )
            for child in card.winfo_children():
                child.bind(
                    "<Button-1>",
                    lambda e, c=card, i=item["name"], q=qty_var, iid=item["item_id"], s=selected_state:
                    toggle_select(e, c, i, q, iid, s)
                )
 # ======= LEFT ACTION PANEL (RESERVE + CART + BACK) ======= #
    side_bg = "#fff1fb"
    side_text = "#1f1722"
    side_accent = "#0b4bff"
    action_bar = tk.Frame(reserve_win, bg=side_bg, width=300)
    action_bar.pack(side="left", fill="y")
    action_bar.pack_propagate(False)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    brand = tk.Frame(action_bar, bg=side_bg)
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg=side_bg, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=side_bg, fg=side_accent, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(action_bar, text="Reserve Tools", bg=side_bg, fg=side_accent, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(0, 18))

    def side_button(parent, text, command, bg=side_bg, fg=side_text):
        return tk.Button(parent, text=text, bg=bg, fg=fg, font=("Arial", 15, "bold"), width=20, height=2, relief="flat", bd=0, anchor="w", padx=24, activebackground="#ead7ef", activeforeground=side_accent, command=command)

    side_button(action_bar, "Reserve Selected", reserve_selected).pack(fill="x", padx=20, pady=6)
    side_button(action_bar, "My Reserve Cart", lambda: open_reserve_cart(reserve_win, faculty)).pack(fill="x", padx=20, pady=6)

    footer = tk.Frame(action_bar, bg=side_bg)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)

    def back_to_dashboard():
        reserve_win.destroy()
        if parent_win and parent_win.winfo_exists():
            parent_win.deiconify()
            parent_win.attributes("-fullscreen", True)
            parent_win.lift()
            parent_win.focus_force()

    side_button(footer, "Back", back_to_dashboard, "#800000", "white").pack(fill="x")
    reserve_win.protocol("WM_DELETE_WINDOW", back_to_dashboard)

    # ======= AUTO-REFRESH FUNCTION =======
    def auto_refresh_items():
        if not reserve_win.winfo_exists():
            return
        load_items()  # reload DB data
        reserve_win.after(3000, auto_refresh_items)  # refresh every 3 seconds

    # ✅ Start-up
    load_items()          # Initial load
    auto_refresh_items()  # Continuous auto-refresh

# ---------------- RESERVE CART ---------------- #
def open_reserve_cart(root, faculty):
    parent_win = root if root and root.winfo_exists() else None
    cart_win = tk.Toplevel(root)
    cart_win.title(f"🗓 Reserve Cart - {faculty.get('name','')}")
    cart_win.attributes("-fullscreen", True)
    cart_win.lift()
    cart_win.focus_force()
    cart_win.configure(bg="#f7e8f5")

    # ======= HEADER (Borrow-style) =======
    header = tk.Frame(cart_win, bg="#800000")
    header.pack(fill="x")
    tk.Label(
        header, text=f"🗓 My Reserve Cart - {faculty.get('name','')}",
        font=("Segoe UI", 20, "bold"),
        bg="#800000", fg="white", pady=12
    ).pack()

    # ======= MAIN BODY =======
    body = tk.Frame(cart_win, bg="#f7e8f5")
    body.pack(fill="both", expand=True, padx=20, pady=10)

    # Left scrollable list
    left = tk.Frame(body, bg="#f7e8f5")
    left.pack(side="left", fill="both", expand=True)

    canvas = tk.Canvas(left, bg="#f7e8f5", highlightthickness=0)
    scrollbar = ttk.Scrollbar(left, orient="vertical", command=canvas.yview)
    list_frame = tk.Frame(canvas, bg="#f7e8f5")
    canvas.create_window((0, 0), window=list_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    list_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # ======= LEFT PANEL (Borrow-style) =======
    side_bg = "#fff1fb"
    side_text = "#1f1722"
    side_accent = "#0b4bff"
    right = tk.Frame(body, width=300, bg=side_bg)
    right.pack(side="left", fill="y", before=left)
    right.pack_propagate(False)

    brand = tk.Frame(right, bg=side_bg)
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg=side_bg, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=side_bg, fg=side_accent, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(right, text="Reserve Cart", bg=side_bg, fg=side_accent, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(0, 12))

    summary_label = tk.Label(
        right, text="Selected: 0 items | Total Qty: 0",
        font=("Arial", 12, "bold"),
        bg=side_bg,
        fg=side_text
    )
    summary_label.pack(fill="x", padx=24, pady=(0, 18))

    def styled_button(parent, text, color=side_bg, cmd=None, fg=side_text, active_bg="#ead7ef", active_fg=side_accent):
        return tk.Button(
            parent, text=text, bg=color, fg=fg,
            font=("Arial", 15, "bold"),
            width=20, height=2, relief="flat", bd=0, anchor="w", padx=24, cursor="hand2",
            activebackground=active_bg,
            activeforeground=active_fg,
            command=cmd
        )

    # ======= INTERNAL FUNCTIONS =======
    selected = {}
    visible_cart_items = {}

    def update_summary():
        total_selected = 0
        total_qty = 0
        for cid, info in selected.items():
            try:
                qty = int(info["qty"].get()) if hasattr(info["qty"], "get") else int(info["qty"])
                if info["selected"]:
                    total_selected += 1
                    total_qty += qty
            except Exception:
                pass
        summary_label.config(text=f"Selected: {total_selected} items | Total Qty: {total_qty}")

    def load_cart():
        nonlocal visible_cart_items
        visible_cart_items = {}
        for w in list_frame.winfo_children():
            w.destroy()
        selected.clear()
        update_summary()

        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT 
                MIN(c.id) AS cart_id,
                MIN(i.id) AS item_id,
                i.name,
                i.category,
                i.image_path,
                SUM(c.quantity) AS quantity,
                (
                    SELECT COUNT(*) FROM items AS ii
                    WHERE ii.name = i.name AND ii.status IN ('available','partially_reserved')
                ) AS stock
            FROM reserve_cart c
            JOIN items i ON c.item_id = i.id
            WHERE c.user_id = %s
            GROUP BY i.name, i.category, i.image_path
            ORDER BY i.name ASC
        """, (faculty["id"],))
        rows = cur.fetchall()
        cur.close()
        conn.close()

        if not rows:
            tk.Label(list_frame, text="Your reserve cart is empty.",
                     font=("Arial", 14), bg="#f7e8f5", fg="#6f6474").pack(pady=30)
            return

        for r in rows:
            name = r["name"]
            qty = int(r["quantity"] or 1)
            stock = int(r["stock"] or 0)
            img_file = r["image_path"]
            available = stock > 0

            card = tk.Frame(
                list_frame,
                bg="white" if available else "#f0f0f0",
                bd=0, relief="solid", padx=20, pady=10,
                highlightthickness=4, highlightbackground="#dcdde1"
            )
            card.pack(fill="x", pady=6, padx=8)

            # Image
            leftc = tk.Frame(card, bg="white")
            leftc.pack(side="left", padx=8, pady=8)

            try:
                img_path = os.path.join("images", img_file) if img_file else None
                if img_path and os.path.exists(img_path):
                    img = Image.open(img_path).resize((80, 80))
                    photo = ImageTk.PhotoImage(img)
                else:
                    photo = ImageTk.PhotoImage(Image.new("RGB", (80, 80), "gray"))
            except Exception:
                photo = ImageTk.PhotoImage(Image.new("RGB", (80, 80), "gray"))

            thumbnail = tk.Label(leftc, image=photo, bg="white")
            thumbnail.image = photo
            thumbnail.pack()

            # Info
            center = tk.Frame(card, bg="white")
            center.pack(side="left", fill="x", expand=True, padx=10)
            tk.Label(center, text=name, font=("Segoe UI", 12, "bold"),
                     bg="white", anchor="w").pack(fill="x")
            tk.Label(center, text=f"Stock: {stock} | In Cart: {qty}",
                     bg="white", fg="#2ecc71" if available else "#e74c3c",
                     font=("Segoe UI", 10), anchor="w").pack(fill="x", pady=(3, 0))

            # Right controls
            rightc = tk.Frame(card, bg="white")
            rightc.pack(side="right", padx=10, pady=8)
            qty_var = tk.StringVar(value=str(qty))
            create_quantity_stepper(rightc, qty_var, stock, command=update_summary, bg="white").pack(side="left", padx=5)
            if available:
                visible_cart_items[name] = {"qty": qty_var, "item_id": r["item_id"]}

            def remove_this(item_name=name):
                if not messagebox.askyesno("Confirm", f"Remove {item_name}?", parent=cart_win):
                    return
                conn = get_connection()
                if conn:
                    c2 = conn.cursor()
                    c2.execute("""
                        DELETE FROM reserve_cart
                        WHERE user_id = %s
                        AND item_id IN (SELECT id FROM items WHERE name = %s)
                    """, (faculty["id"], item_name))
                    conn.commit()
                    c2.close()
                    conn.close()
                load_cart()

            tk.Button(rightc, text="Remove", bg="#800000", fg="white",
                      relief="flat", command=remove_this).pack(side="left", padx=6)

            # Highlight select
            selected_state = {"selected": False}

            def toggle_select(event=None, c=card, n=name, q=qty_var, item_id=None):
                if not selected_state["selected"]:
                    # ✅ Highlight the selected card
                    c.config(highlightbackground="#27ae60", highlightcolor="#27ae60")
                    selected_state["selected"] = True

                    # ✅ Make sure item_id is stored correctly
                    selected[n] = {
                        "qty": q,
                        "selected": True,
                        "item_id": item_id if item_id is not None else None
                    }

                else:
                    # ❌ Unselect and revert appearance
                    c.config(highlightbackground="#dcdde1", highlightcolor="#dcdde1")
                    selected_state["selected"] = False

                    # ✅ Safely remove the item from selection
                    if n in selected:
                        del selected[n]

                update_summary()

            card.bind("<Button-1>", lambda event, c=card, n=name, q=qty_var, iid=r["item_id"]: toggle_select(event, c, n, q, iid))

            for child in card.winfo_children():
                child.bind("<Button-1>", lambda event, c=card, n=name, q=qty_var, iid=r["item_id"]: toggle_select(event, c, n, q, iid))

        update_summary()

    # ======= BUTTONS (Borrow-style right panel) =======
    def select_all():
        for w in list_frame.winfo_children():
            if isinstance(w, tk.Frame):
                w.config(highlightbackground="#27ae60")
        selected.clear()
        for name, data in visible_cart_items.items():
            selected[name] = {
                "qty": data["qty"],
                "selected": True,
                "item_id": data["item_id"]
            }
        update_summary()

    def clear_all():
        if not messagebox.askyesno("Confirm", "Clear all items?", parent=cart_win):
            return
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM reserve_cart WHERE user_id = %s", (faculty["id"],))
        conn.commit()
        cur.close()
        conn.close()
        load_cart()

    def remove_selected():
        # Check if user has selected anything
        if not selected:
            messagebox.showwarning("No selection", "Please select at least one item to remove.", parent=cart_win)
            return

        # Confirm action
        if not messagebox.askyesno("Confirm Remove", "Are you sure you want to remove the selected items?", parent=cart_win):
            return

        # Connect to database
        conn = get_connection()
        cur = conn.cursor()

        try:
            # Loop through all selected items and delete them by item_id
            for n, data in selected.items():
                item_id = data.get("item_id")
                if not item_id:
                    print(f"⚠ Skipped item '{n}' because item_id is missing.")
                    continue

                cur.execute("""
                    DELETE FROM reserve_cart
                    WHERE user_id = %s
                    AND item_id IN (SELECT id FROM items WHERE name = %s)
                """, (faculty["id"], n))

            conn.commit()
            messagebox.showinfo("Removed", "Selected items have been removed from your reserve cart.", parent=cart_win)

            # Refresh cart display
            load_cart()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to remove selected items:\n{e}", parent=cart_win)
        finally:
            cur.close()
            conn.close()


    def send_request():
        import datetime
        from tkinter import Toplevel, Label, Button, StringVar, OptionMenu, messagebox
        from tkcalendar import Calendar

        chosen = [(cid, d) for cid, d in selected.items()]
        if not chosen:
            messagebox.showwarning("No Selection", "Please select at least one item to reserve.", parent=cart_win)
            return

        # ---------- FULLSCREEN POPUP ----------
        picker = Toplevel(cart_win)
        picker.title("Select Reservation Date & Time")
        picker.attributes("-fullscreen", True)
        picker.configure(bg="#ecf0f1")

        # ---------- CENTERED CONTAINER ----------
        center_frame = tk.Frame(picker, bg="#ecf0f1")
        center_frame.place(relx=0.5, rely=0.45, anchor="center")

        # ---------- FONTS ----------
        TITLE_FONT = ("Arial", 28, "bold")
        LABEL_FONT = ("Arial", 22, "bold")
        TIME_FONT  = ("Arial", 20)
        BTN_FONT   = ("Arial", 20, "bold")

        # ---------- DATE TITLE ----------
        Label(center_frame, text="Select Reservation Date:", font=TITLE_FONT, bg="#ecf0f1").pack(pady=20)

        # ---------- CALENDAR ----------
        today = datetime.date.today()
        cal = Calendar(
            center_frame,
            selectmode="day",
            date_pattern="yyyy-mm-dd",
            mindate=today,
            background="#2c3e50",
            headersbackground="#34495e",
            foreground="white",
            normalbackground="#ecf0f1",
            weekendbackground="#bdc3c7",
            font=("Arial", 20),
            selectforeground="white",
            selectbackground="#800000",
        )
        cal.pack(pady=20)

        # ---------- TIME TITLE ----------
        Label(center_frame, text="Select Time:", font=LABEL_FONT, bg="#ecf0f1").pack(pady=20)

        # ---------- TIME PICKER ----------
        time_frame = tk.Frame(center_frame, bg="#ecf0f1")
        time_frame.pack(pady=10)

        hour_var = tk.IntVar(value=9)
        minute_var = tk.IntVar(value=0)
        am_pm_var = tk.StringVar(value="AM")

        hour_spin = tk.Spinbox(time_frame, from_=1, to=12, width=5, font=TIME_FONT, textvariable=hour_var)
        hour_spin.pack(side="left", padx=10)

        Label(time_frame, text=":", bg="#ecf0f1", font=LABEL_FONT).pack(side="left")

        minute_spin = tk.Spinbox(time_frame, from_=0, to=59, width=5, font=TIME_FONT,
                                format="%02.0f", textvariable=minute_var)
        minute_spin.pack(side="left", padx=10)

        am_pm_menu = OptionMenu(time_frame, am_pm_var, "AM", "PM")
        am_pm_menu.config(font=TIME_FONT, width=6)
        am_pm_menu.pack(side="left", padx=10)

        # ---------- CONFIRM LOGIC ----------
        def confirm_date_time():
            reserve_date = cal.get_date()

            hour = int(hour_var.get())
            minute = int(minute_var.get())
            am_pm = am_pm_var.get()

            # Convert to 24-hour time for MySQL
            if am_pm == "PM" and hour != 12:
                hour += 12
            elif am_pm == "AM" and hour == 12:
                hour = 0
            reserve_time = f"{hour:02}:{minute:02}"

            # Validate against current time
            try:
                selected_dt = datetime.datetime.strptime(f"{reserve_date} {reserve_time}", "%Y-%m-%d %H:%M")
                if selected_dt < datetime.datetime.now():
                    messagebox.showwarning("Invalid Selection", "You cannot select a past date/time.", parent=picker)
                    return
            except ValueError:
                messagebox.showerror("Invalid Input", "Please select a valid date/time.", parent=picker)
                return

            display_time = f"{hour_var.get():02}:{minute_var.get():02} {am_pm}"
            if not messagebox.askyesno(
                "Confirm Reservation",
                f"Send reservation request for:\n\n📅 {reserve_date}\n⏰ {display_time}",
                parent=picker
            ):
                return

            # ---------- DATABASE INSERT ----------
            conn = get_connection()
            cur = conn.cursor()
            added = 0

            try:
                for cid, d in chosen:
                    qty = int(d["qty"].get()) if hasattr(d["qty"], "get") else int(d["qty"])
                    item_id = d.get("item_id")

                    if not item_id:
                        messagebox.showerror(
                            "Error",
                            f"This item has no item_id set: {d.get('name', 'unknown')}",
                            parent=picker
                        )
                        return

                    cur.execute("""
                        INSERT INTO transactions
                        (user_id, item_id, type, status, quantity, created_at, reserve_date, reserve_time)
                        VALUES (%s, %s, 'reserve', 'pending', %s, NOW(), %s, %s)
                    """, (faculty["id"], item_id, qty, reserve_date, reserve_time))

                    # Clean up the cart
                    cur.execute("""
                        DELETE FROM reserve_cart 
                        WHERE user_id=%s AND item_id=%s
                    """, (faculty["id"], d["item_id"]))

                    added += 1

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    f"Reservation set for {reserve_date} at {display_time}.",
                    parent=picker
                )
                picker.destroy()
                load_cart()

            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Failed to send reservation: {e}", parent=picker)
            finally:
                cur.close()
                conn.close()

        # ---------- BUTTONS ----------
        btn_frame = tk.Frame(center_frame, bg="#ecf0f1")
        btn_frame.pack(pady=30)

        Button(
            btn_frame, text="Confirm", font=BTN_FONT,
            bg="#800000", fg="white", width=14, height=2,
            command=confirm_date_time
        ).pack(side="left", padx=20)

        Button(
            btn_frame, text="Cancel", font=BTN_FONT,
            bg="#800000", fg="white", width=14, height=2,
            command=picker.destroy
        ).pack(side="left", padx=20)



    # Add buttons (left panel)
    styled_button(right, "Select All", cmd=select_all).pack(fill="x", padx=20, pady=6)
    styled_button(right, "Send Reserve Request", cmd=send_request).pack(fill="x", padx=20, pady=6)
    styled_button(right, "Remove Selected", cmd=remove_selected).pack(fill="x", padx=20, pady=6)
    styled_button(right, "Clear All", cmd=clear_all).pack(fill="x", padx=20, pady=6)

    try:
        from user_dashboard import open_cart_window
        styled_button(right, "Borrow Cart", cmd=lambda: [cart_win.destroy(), open_cart_window(root, faculty)]).pack(fill="x", padx=20, pady=6)
    except Exception:
        styled_button(right, "Borrow Cart", "#95a5a6", lambda: None, "white").pack(fill="x", padx=20, pady=6)

    footer = tk.Frame(right, bg=side_bg)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)

    def back_to_reserve_items():
        cart_win.destroy()
        if parent_win and parent_win.winfo_exists():
            parent_win.deiconify()
            parent_win.attributes("-fullscreen", True)
            parent_win.lift()
            parent_win.focus_force()

    styled_button(footer, "Back", "#800000", back_to_reserve_items, "white").pack(fill="x")
    cart_win.protocol("WM_DELETE_WINDOW", back_to_reserve_items)
    # Load cart items
    load_cart()


# ---------------- REDESIGNED FACULTY DASHBOARD OVERRIDE ---------------- #
# Placed last so this function replaces the older centered-button dashboard.
FACULTY_DASHBOARD_UI_VERSION = "sidebar-overview-2026-04-30"
FACULTY_PRIMARY = "#800000"
FACULTY_ACCENT = "#0b4bff"
FACULTY_BG = "#f7e8f5"
FACULTY_PANEL = "#fff7ff"
FACULTY_CARD = "#f4dcff"
FACULTY_SIDEBAR = "#fff1fb"
FACULTY_TEXT = "#1f1722"
FACULTY_MUTED = "#6f6474"


def _faculty_count(cursor, query, params=()):
    try:
        cursor.execute(query, params)
        row = cursor.fetchone()
        if not row:
            return 0
        return (next(iter(row.values())) if isinstance(row, dict) else row[0]) or 0
    except Exception:
        return 0


def _faculty_rows(cursor, query, params=()):
    try:
        cursor.execute(query, params)
        return cursor.fetchall()
    except Exception:
        return []


def _faculty_stats(user_id):
    stats = {
        "pending": 0,
        "released": 0,
        "returned": 0,
        "reserved": 0,
        "borrow_cart": 0,
        "reserve_cart": 0,
        "types": {"borrow": 0, "reserve": 0, "return": 0},
        "statuses": [],
        "recent": [],
    }
    conn = get_connection()
    if not conn:
        return stats

    cursor = conn.cursor(dictionary=True)
    try:
        stats["pending"] = _faculty_count(cursor, "SELECT COUNT(*) AS total FROM transactions WHERE user_id=%s AND status='pending'", (user_id,))
        stats["released"] = _faculty_count(cursor, """
            SELECT COUNT(*) AS total
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s
            AND t.status='released'
            AND t.type IN ('borrow','reserve')
            AND i.category != 'Consumables'
        """, (user_id,))
        stats["returned"] = _faculty_count(cursor, """
            SELECT COUNT(*) AS total
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s
            AND t.status='returned'
            AND t.type IN ('borrow','reserve')
            AND i.category != 'Consumables'
        """, (user_id,))
        stats["reserved"] = _faculty_count(cursor, """
            SELECT COUNT(*) AS total
            FROM transactions
            WHERE user_id=%s
            AND (
                status='return_pending'
                OR (type='reserve' AND status='approved')
            )
        """, (user_id,))
        stats["borrow_cart"] = _faculty_count(cursor, "SELECT COALESCE(SUM(quantity), 0) AS total FROM cart WHERE user_id=%s", (user_id,))
        stats["reserve_cart"] = _faculty_count(cursor, "SELECT COALESCE(SUM(quantity), 0) AS total FROM reserve_cart WHERE user_id=%s", (user_id,))
        for row in _faculty_rows(cursor, "SELECT type, COUNT(*) AS total FROM transactions WHERE user_id=%s GROUP BY type", (user_id,)):
            stats["types"][row["type"]] = row["total"]
        stats["statuses"] = _faculty_rows(cursor, """
            SELECT status, COUNT(*) AS total
            FROM transactions
            WHERE user_id=%s
            GROUP BY status
            ORDER BY total DESC
            LIMIT 6
        """, (user_id,))
        stats["recent"] = _faculty_rows(cursor, """
            SELECT t.type, t.status, t.quantity, i.name AS item_name, COALESCE(t.updated_at, t.created_at) AS activity_at
            FROM transactions t
            LEFT JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s
            ORDER BY COALESCE(t.updated_at, t.created_at) DESC
            LIMIT 6
        """, (user_id,))
    finally:
        cursor.close()
        conn.close()
    return stats


def _clear_faculty_frame(frame):
    for child in frame.winfo_children():
        child.destroy()


def _faculty_stat_card(parent, title, value, note, row, column, bg=FACULTY_CARD):
    card = tk.Frame(parent, bg=bg, highlightbackground="#d8b9e4", highlightthickness=1)
    card.grid(row=row, column=column, padx=8, pady=8, sticky="nsew")
    tk.Label(card, text=title, bg=bg, fg=FACULTY_TEXT, font=("Arial", 12, "bold"), anchor="w").pack(fill="x", padx=18, pady=(14, 2))
    tk.Label(card, text=str(value), bg=bg, fg="#09060a", font=("Arial", 25, "bold"), anchor="w").pack(fill="x", padx=18)
    tk.Label(card, text=note, bg=bg, fg=FACULTY_MUTED, font=("Arial", 10), anchor="w").pack(fill="x", padx=18, pady=(2, 14))


def _faculty_draw_chart(canvas, values):
    canvas.delete("all")
    width = int(canvas["width"])
    height = int(canvas["height"])
    pad = 34
    labels = list(values.keys())
    counts = [int(values[label] or 0) for label in labels]
    max_count = max(counts + [1])
    colors = [FACULTY_ACCENT, "#ff5a1f", FACULTY_PRIMARY]
    canvas.create_line(pad, height - pad, width - 20, height - pad, fill="#bda8c7")
    canvas.create_line(pad, 18, pad, height - pad, fill="#bda8c7")
    available_width = width - pad - 40
    bar_width = max(42, available_width // max(len(labels) * 2, 1))
    gap = (available_width - (bar_width * len(labels))) // max(len(labels), 1)
    for index, label in enumerate(labels):
        x1 = pad + gap // 2 + index * (bar_width + gap)
        bar_height = int((height - pad - 36) * (counts[index] / max_count))
        y1 = height - pad - bar_height
        x2 = x1 + bar_width
        canvas.create_rectangle(x1, y1, x2, height - pad, fill=colors[index], outline="")
        canvas.create_text((x1 + x2) // 2, y1 - 10, text=str(counts[index]), fill=FACULTY_TEXT, font=("Arial", 10, "bold"))
        canvas.create_text((x1 + x2) // 2, height - 14, text=label.title(), fill=FACULTY_TEXT, font=("Arial", 10))


def _faculty_status_list(parent, statuses):
    if not statuses:
        tk.Label(parent, text="No transactions yet", bg=FACULTY_PANEL, fg=FACULTY_MUTED, font=("Arial", 12)).pack(anchor="w", padx=18, pady=10)
        return

    max_total = max([row["total"] for row in statuses] + [1])
    for row in statuses:
        line = tk.Frame(parent, bg=FACULTY_PANEL)
        line.pack(fill="x", padx=18, pady=6)
        label = str(row["status"]).replace("_", " ").title()
        tk.Label(line, text=label, bg=FACULTY_PANEL, fg=FACULTY_TEXT, font=("Arial", 11, "bold"), width=16, anchor="w").pack(side="left")
        bar_wrap = tk.Frame(line, bg="#ead7ef", height=12)
        bar_wrap.pack(side="left", fill="x", expand=True, padx=8)
        tk.Frame(bar_wrap, bg=FACULTY_ACCENT, height=12).place(relx=0, rely=0, relheight=1, relwidth=max(row["total"] / max_total, 0.05))
        tk.Label(line, text=str(row["total"]), bg=FACULTY_PANEL, fg=FACULTY_TEXT, font=("Arial", 11, "bold"), width=4).pack(side="right")


def _show_faculty_overview(content_frame, user, force=True, refresh_token=None):
    if not content_frame.winfo_exists():
        return

    if refresh_token is None:
        refresh_token = object()
        content_frame._overview_refresh_token = refresh_token

    def schedule_next():
        if content_frame.winfo_exists() and getattr(content_frame, "_overview_refresh_token", None) is refresh_token:
            content_frame.after(5000, lambda: _show_faculty_overview(content_frame, user, force=False, refresh_token=refresh_token))

    stats = _faculty_stats(user["id"])
    snapshot = repr(stats)
    if not force and getattr(content_frame, "_overview_snapshot", None) == snapshot:
        schedule_next()
        return
    #Coder: Jeim Stoffel V. Laroza
    content_frame._overview_snapshot = snapshot
    _clear_faculty_frame(content_frame)

    header = tk.Frame(content_frame, bg=FACULTY_BG)
    header.pack(fill="x", padx=20, pady=(18, 6))
    tk.Label(header, text="Dashboard Overview", bg=FACULTY_BG, fg=FACULTY_TEXT, font=("Arial", 24, "bold")).pack(side="left")

    summary = tk.Frame(content_frame, bg=FACULTY_BG)
    summary.pack(fill="x", padx=12, pady=4)
    for col in range(4):
        summary.grid_columnconfigure(col, weight=1)
    _faculty_stat_card(summary, "Pending Requests", stats["pending"], "waiting for admin review", 0, 0, "#f7d8e8")
    _faculty_stat_card(summary, "Released Items", stats["released"], "currently available for return", 0, 1)
    _faculty_stat_card(summary, "Returned Items", stats["returned"], "completed returns", 0, 2)
    _faculty_stat_card(summary, "Cart Items", stats["borrow_cart"] + stats["reserve_cart"], f"{stats['borrow_cart']} borrow, {stats['reserve_cart']} reserve", 0, 3)

    middle = tk.Frame(content_frame, bg=FACULTY_BG)
    middle.pack(fill="both", expand=True, padx=20, pady=8)
    middle.grid_columnconfigure(0, weight=2)
    middle.grid_columnconfigure(1, weight=1)
    middle.grid_columnconfigure(2, weight=1)
    middle.grid_rowconfigure(0, weight=1)

    chart_panel = tk.Frame(middle, bg=FACULTY_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    chart_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
    tk.Label(chart_panel, text="Your Transaction Types", bg=FACULTY_PANEL, fg=FACULTY_TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(14, 4))
    chart = tk.Canvas(chart_panel, width=430, height=230, bg=FACULTY_PANEL, highlightthickness=0)
    chart.pack(fill="both", expand=True, padx=12, pady=(0, 12))
    _faculty_draw_chart(chart, stats["types"])

    quick_panel = tk.Frame(middle, bg=FACULTY_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    quick_panel.grid(row=0, column=1, sticky="nsew", padx=10)
    tk.Label(quick_panel, text="Quick Summary", bg=FACULTY_PANEL, fg=FACULTY_TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(14, 8))
    for label, value in (("Approved Reserve/Return Pending", stats["reserved"]), ("Borrow Cart", stats["borrow_cart"]), ("Reserve Cart", stats["reserve_cart"]), ("Pending", stats["pending"]), ("Released", stats["released"])):
        row = tk.Frame(quick_panel, bg=FACULTY_PANEL)
        row.pack(fill="x", padx=18, pady=8)
        tk.Label(row, text=label, bg=FACULTY_PANEL, fg=FACULTY_MUTED, font=("Arial", 11), anchor="w").pack(side="left")
        tk.Label(row, text=str(value), bg=FACULTY_PANEL, fg=FACULTY_TEXT, font=("Arial", 15, "bold"), anchor="e").pack(side="right")

    status_panel = tk.Frame(middle, bg=FACULTY_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    status_panel.grid(row=0, column=2, sticky="nsew", padx=(10, 0))
    tk.Label(status_panel, text="Status Breakdown", bg=FACULTY_PANEL, fg=FACULTY_TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(14, 8))
    _faculty_status_list(status_panel, stats["statuses"])

    recent_panel = tk.Frame(content_frame, bg=FACULTY_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    recent_panel.pack(fill="x", padx=20, pady=(4, 20))
    tk.Label(recent_panel, text="Recent Activity", bg=FACULTY_PANEL, fg=FACULTY_TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(12, 4))
    if stats["recent"]:
        for row in stats["recent"]:
            text = f"{row.get('type', '').title()} {row.get('quantity') or 1} x {row.get('item_name') or 'Item'} ({row.get('status')})"
            tk.Label(recent_panel, text=text, bg=FACULTY_PANEL, fg=FACULTY_MUTED, font=("Arial", 11), anchor="w").pack(fill="x", padx=18, pady=3)
    else:
        tk.Label(recent_panel, text="No recent activity", bg=FACULTY_PANEL, fg=FACULTY_MUTED, font=("Arial", 11), anchor="w").pack(fill="x", padx=18, pady=(3, 12))
    schedule_next()


def open_faculty_dashboard(root, user):
    print(f"Loading faculty dashboard UI: {FACULTY_DASHBOARD_UI_VERSION}")
    win = tk.Toplevel(root)
    win.title("Faculty Dashboard")
    win.withdraw()
    win.configure(bg=FACULTY_BG)

    shell = tk.Frame(win, bg=FACULTY_BG)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg=FACULTY_SIDEBAR, width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg=FACULTY_SIDEBAR)
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg=FACULTY_SIDEBAR, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=FACULTY_SIDEBAR, fg=FACULTY_ACCENT, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="Faculty Portal", bg=FACULTY_SIDEBAR, fg=FACULTY_ACCENT, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(0, 18))

    content = tk.Frame(shell, bg=FACULTY_BG)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=FACULTY_BG, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text=f"Welcome, {user['name']} (Faculty)", bg=FACULTY_BG, fg=FACULTY_TEXT, font=("Arial", 22, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Button(topbar, text=f"Notifications ({get_unread_count(user['id'])})", bg="#ffffff", fg=FACULTY_TEXT, font=("Arial", 12, "bold"), relief="flat", padx=22, pady=10, command=lambda: open_notifications_window(win, user["id"])).pack(side="right", padx=24)

    main_area = tk.Frame(content, bg=FACULTY_BG)
    main_area.pack(fill="both", expand=True)

    btn_style = {
        "font": ("Arial", 15, "bold"),
        "width": 20,
        "height": 2,
        "relief": "flat",
        "bd": 0,
        "anchor": "w",
        "padx": 24,
        "activebackground": "#ead7ef",
        "activeforeground": FACULTY_ACCENT,
    }
    nav_buttons = []

    def add_nav(text, command, active=False):
        button = tk.Button(sidebar, text=text, bg="#d9c7ff" if active else FACULTY_SIDEBAR, fg=FACULTY_ACCENT if active else FACULTY_TEXT, command=command, **btn_style)
        button.pack(fill="x", padx=20, pady=6)
        nav_buttons.append(button)
        return button

    def set_active(active_button):
        for button in nav_buttons:
            button.configure(bg=FACULTY_SIDEBAR, fg=FACULTY_TEXT)
        active_button.configure(bg="#d9c7ff", fg=FACULTY_ACCENT)

    overview_button = add_nav("Overview", lambda: None, active=True)
    overview_button.configure(command=lambda: [set_active(overview_button), _show_faculty_overview(main_area, user)])
    add_nav("Borrow Items", lambda: open_borrow_items(win, user))
    add_nav("Return Items", lambda: open_return_items(win, user))
    add_nav("Reserve Items", lambda: open_reserve_items(win, user))
    add_nav("My Cart", lambda: open_cart_window(win, user))
    add_nav("History", lambda: open_history(win, user))

    footer = tk.Frame(sidebar, bg=FACULTY_SIDEBAR)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Logout", bg=FACULTY_PRIMARY, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=lambda: logout_and_return(win)).pack(fill="x")

    _show_faculty_overview(main_area, user)
    win.bind("<Escape>", lambda e: win.destroy())
    win.update_idletasks()
    win.attributes("-fullscreen", True)
    win.deiconify()
    win.lift()
    win.focus_force()


# ---------------- REDESIGNED FACULTY HISTORY OVERRIDE ---------------- #
def open_history(root, user):
    hist_win = tk.Toplevel(root)
    hist_win.title("History")
    hist_win.attributes("-fullscreen", True)
    hist_win.lift()
    hist_win.focus_force()
    hist_win.configure(bg=FACULTY_BG)

    shell = tk.Frame(hist_win, bg=FACULTY_BG)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg=FACULTY_SIDEBAR, width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg=FACULTY_SIDEBAR)
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg=FACULTY_SIDEBAR, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=FACULTY_SIDEBAR, fg=FACULTY_ACCENT, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="History", bg=FACULTY_SIDEBAR, fg=FACULTY_ACCENT, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(0, 18))

    content = tk.Frame(shell, bg=FACULTY_BG)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=FACULTY_BG, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text=f"History - {user['name']}", bg=FACULTY_BG, fg=FACULTY_TEXT, font=("Arial", 24, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="Faculty Records", bg="#ffffff", fg=FACULTY_TEXT, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    style = ttk.Style(hist_win)
    style.theme_use("default")
    style.configure("FacultyHistory.TNotebook", background=FACULTY_BG, borderwidth=0)
    style.configure("FacultyHistory.TNotebook.Tab", background=FACULTY_SIDEBAR, foreground=FACULTY_TEXT, padding=(18, 10), font=("Arial", 11, "bold"))
    style.map("FacultyHistory.TNotebook.Tab", background=[("selected", "#d9c7ff")], foreground=[("selected", FACULTY_ACCENT)])
    style.configure("FacultyHistory.Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=FACULTY_TEXT, rowheight=32, font=("Arial", 10), borderwidth=0)
    style.configure("FacultyHistory.Treeview.Heading", background="#f4dcff", foreground=FACULTY_TEXT, font=("Arial", 10, "bold"), relief="flat")
    style.map("FacultyHistory.Treeview", background=[("selected", "#d9c7ff")], foreground=[("selected", FACULTY_TEXT)])

    notebook = ttk.Notebook(content, style="FacultyHistory.TNotebook")
    notebook.pack(fill="both", expand=True, padx=24, pady=(0, 24))

    def make_tree(parent, cols):
        frame = tk.Frame(parent, bg=FACULTY_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        tree = ttk.Treeview(frame, columns=cols, show="headings", style="FacultyHistory.Treeview")
        for col in cols:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=180, anchor="center")
        tree.pack(side="left", fill="both", expand=True, padx=14, pady=14)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y", pady=14)
        return tree

    basic_cols = ("id", "item", "status", "created_at")
    reserve_cols = ("id", "item", "status", "created_at", "reserve_date", "reserve_time")
    borrow_frame = tk.Frame(notebook, bg=FACULTY_BG)
    return_frame = tk.Frame(notebook, bg=FACULTY_BG)
    reserve_frame = tk.Frame(notebook, bg=FACULTY_BG)
    notebook.add(borrow_frame, text="Borrow History")
    notebook.add(return_frame, text="Return History")
    notebook.add(reserve_frame, text="Reserve History")
    borrow_tree = make_tree(borrow_frame, basic_cols)
    return_tree = make_tree(return_frame, basic_cols)
    reserve_tree = make_tree(reserve_frame, reserve_cols)

    def load_basic(tree, tx_type):
        for row in tree.get_children():
            tree.delete(row)
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.id, i.name, t.status, t.created_at
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s AND t.type=%s
            ORDER BY t.created_at DESC
        """, (user["id"], tx_type))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        if not rows:
            tree.insert("", "end", values=("", f"No {tx_type} history available", "", ""))
            return
        for row in rows:
            tree.insert("", "end", values=(row["id"], row["name"], row["status"], row["created_at"]))

    def load_reserve_history():
        for row in reserve_tree.get_children():
            reserve_tree.delete(row)
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.id, i.name, t.status, t.created_at, t.reserve_date, t.reserve_time
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s AND t.type='reserve'
            ORDER BY t.created_at DESC
        """, (user["id"],))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        if not rows:
            reserve_tree.insert("", "end", values=("", "No reserve history available", "", "", "", ""))
            return
        for row in rows:
            reserve_tree.insert("", "end", values=(
                row["id"],
                row["name"],
                row["status"],
                row["created_at"],
                row["reserve_date"].strftime("%b %d, %Y") if row["reserve_date"] else "-",
                datetime.datetime.strptime(str(row["reserve_time"])[:-3], "%H:%M").strftime("%I:%M %p") if row["reserve_time"] else "-",
            ))

    load_basic(borrow_tree, "borrow")
    load_basic(return_tree, "return")
    load_reserve_history()

    def go_back():
        if hist_win.winfo_exists():
            hist_win.destroy()
        if root and root.winfo_exists():
            root.deiconify()
            root.attributes("-fullscreen", True)
            root.lift()
            root.focus_force()
        else:
            open_faculty_dashboard(root, user)

    footer = tk.Frame(sidebar, bg=FACULTY_SIDEBAR)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Back", bg=FACULTY_PRIMARY, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=go_back).pack(fill="x")
    hist_win.protocol("WM_DELETE_WINDOW", go_back)
