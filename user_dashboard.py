import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import sys
import subprocess
from db import get_connection
from tkinter import ttk 
from archived_items import open_archived_items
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

#Coder: Jeim Stoffel V. Laroza
def logout_and_return(win, root):
    win.destroy()
    if root and root.winfo_exists():
        root.deiconify()
        root.attributes("-fullscreen", True)
        root.lift()
        root.focus_force()
        return
    root.deiconify()    # ✅ show RFID window again

# ---------------- USER DASHBOARD ---------------- #
# ---------------- USER DASHBOARD ---------------- #
def open_user_dashboard(root, user):
    # ✅ Create a Toplevel window (child of main Tk)
    win = tk.Toplevel(root)
    win.title("User Dashboard")
    win.configure(bg="#ffffff")

    # ✅ Real fullscreen that’s stable on Raspberry Pi
    win.attributes("-fullscreen", True)
    win.lift()
    win.focus_force()
    win.after(100, lambda: win.state('zoomed'))
    
    # ---------- CONFIGURATION ----------
    PRIMARY_COLOR = "#800000"   # Maroon
    ACCENT_COLOR = "#800000"    # Gold
    TEXT_COLOR = "#800000"      # Maroon text on white
    FONT_HEADER = ("Segoe UI", 22, "bold")
    FONT_BUTTON = ("Segoe UI", 18, "bold")

    # ---------- HEADER ----------
    tk.Label(
        win,
        text=f"Welcome, {user['name']} (User)",
        bg=PRIMARY_COLOR,
        fg="white",
        font=FONT_HEADER,
        pady=15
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
        activebackground="#FFFFFF",
        highlightthickness=0,
        command=lambda: (open_notifications_window(win, user["id"]), refresh_bell())
    )
    bell_btn.place(relx=0.98, y=10, anchor="ne")  # Top-right corner

    refresh_bell()

    # ---------- MAIN FRAME ----------
    frame = tk.Frame(win, bg="#ffffff")
    frame.pack(expand=True)

    # ---------- BUTTON STYLE ----------
    btn_style = {
        "font": FONT_BUTTON,
        "width": 25,
        "height": 2,
        "relief": "flat",
        "bd": 0,
        "bg": PRIMARY_COLOR,
        "fg": "white",
        "activebackground": ACCENT_COLOR,
        "activeforeground": "black",
        "cursor": "hand2"
    }

    # ---------- BUTTONS ----------
    tk.Button(
        frame,
        text="📦 Borrow Items",
        command=lambda: open_borrow_items(win, user),
        **btn_style
    ).pack(pady=20)

    tk.Button(
        frame,
        text="↩ Return Items",
        command=lambda: open_return_items(win, user),
        **btn_style
    ).pack(pady=20)

    tk.Button(
        frame,
        text="🛒 My Cart",
        command=lambda: open_cart_window(win, user),
        **btn_style
    ).pack(pady=20)

    tk.Button(
        frame,
        text="📑 History",
        command=lambda: open_history(win, user),
        **btn_style
    ).pack(pady=20)

    tk.Button(
        frame,
        text="🚪 Logout",
        command=lambda: logout_and_return(win, root),
        **btn_style
    ).pack(pady=40)

    # ---------- FOOTER ----------
    tk.Label(
        win,
        text="© 2025 - E-Borrow System | Manuel S. Enverga University Foundation - Candelaria Inc.",
        bg="#ffffff",
        fg=PRIMARY_COLOR,
        font=("Segoe UI", 10)
    ).pack(side="bottom", pady=10)
    
    win.protocol("WM_DELETE_WINDOW", lambda: logout_and_return(win, root))

    win.mainloop()


# ---------------- CATEGORY SELECTION ---------------- #
def open_borrow_items(root, user):
    category_win = tk.Toplevel(root)
    category_win.title("Select Category")
    category_win.attributes("-fullscreen", True)
    category_win.configure(bg="#ffffff")  # ✅ White background (matches main UI)

    # ---------- CONFIGURATION ----------
    PRIMARY_COLOR = "#800000"   # Maroon
    ACCENT_COLOR = "#510400"    # Gold
    TEXT_COLOR = "#800000"      # Maroon text
    FONT_HEADER = ("Segoe UI", 28, "bold")
    FONT_BUTTON = ("Segoe UI", 20, "bold")

    # ---------- HEADER ----------
    tk.Label(
        category_win,
        text="🛍 Borrow Items",
        font=FONT_HEADER,
        bg=PRIMARY_COLOR,
        fg="white",
        pady=20
    ).pack(fill="x")

    tk.Label(
        category_win,
        text="Select a category to view available items",
        font=("Segoe UI", 18),
        bg="#ffffff",
        fg=TEXT_COLOR,
        pady=10
    ).pack()

    # ---------- MAIN FRAME ----------
    frame = tk.Frame(category_win, bg="#ffffff")
    frame.pack(expand=True)

    # ---------- CATEGORY BUTTON FUNCTION ----------
    def category_button(text, emoji):
        return tk.Button(
            frame,
            text=f"{emoji}  {text}",
            bg=PRIMARY_COLOR,
            fg="white",
            font=FONT_BUTTON,
            width=25,
            height=2,
            relief="flat",
            bd=0,
            cursor="hand2",
            activebackground=ACCENT_COLOR,
            activeforeground="black",
            command=lambda: open_category_items(category_win, user, text)
        )

    # ---------- CATEGORY BUTTONS ----------
    category_button("Electronics", "💻").pack(pady=25)
    category_button("Networking", "🌐").pack(pady=25)
    category_button("Consumables", "🧰").pack(pady=25)

    # ---------- BACK BUTTON ----------
    tk.Button(
        frame,
        text="⬅ Back",
        bg=PRIMARY_COLOR,
        fg="white",
        font=("Segoe UI", 16, "bold"),
        width=31,
        height=2,
        relief="flat",
        bd=0,
        cursor="hand2",
        activebackground=ACCENT_COLOR,
        activeforeground="black",
        command=category_win.destroy
    ).pack(pady=40)

    # ---------- FOOTER ----------
    tk.Label(
        category_win,
        text="© 2025 - E-Borrow System | Manuel S. Enverga University Foundation - Candelaria Inc.",
        bg="#ffffff",
        fg=PRIMARY_COLOR,
        font=("Segoe UI", 10)
    ).pack(side="bottom", pady=10)


# ---------------- ITEM DISPLAY ---------------- #

def open_category_items(prev_win, user, category):
    import os
    from PIL import Image, ImageTk

    prev_win.destroy()

    # ---------- WINDOW SETUP ----------
    win = tk.Toplevel()
    win.title(f"{category} Items")
    win.attributes("-fullscreen", True)
    win.configure(bg="#ffffff")  # White background for clean look

    # ---------- COLOR CONFIG ----------
    PRIMARY_COLOR = "#800000"   # Maroon
    ACCENT_COLOR = "#ffd700"    # Gold
    TEXT_COLOR = "#800000"

    # ---------- HEADER (now on TOP) ----------
    header = tk.Frame(win, bg=PRIMARY_COLOR)
    header.pack(fill="x")

    tk.Label(
        header, text=f"🛒 {category} Items",
        font=("Segoe UI", 26, "bold"),
        bg=PRIMARY_COLOR, fg="white", pady=15
    ).pack(side="left", padx=30)

    # ---------- MAIN SPLIT LAYOUT ----------
    main_frame = tk.Frame(win, bg="#ffffff")
    main_frame.pack(fill="both", expand=True)

    # LEFT: SCROLLABLE AREA
    left_frame = tk.Frame(main_frame, bg="#ffffff")
    left_frame.pack(side="left", fill="both", expand=True)

    canvas = tk.Canvas(left_frame, bg="#ffffff", highlightthickness=0)
    scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=canvas.yview)
    store_frame = tk.Frame(canvas, bg="#ffffff")

    # ✅ Keep the window ID so we can layer it correctly
    store_window = canvas.create_window((0, 0), window=store_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    store_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    # ✅ Let mouse clicks pass through the canvas window (prevents global event block)
    canvas.bind("<Button-1>", lambda e: None)

    # ✅ Fix: properly layer the frame inside the canvas
    canvas.lower(store_window)


    # RIGHT: FIXED PANEL (search + buttons)
    right_frame = tk.Frame(main_frame, bg="#ffffff", width=350, relief="flat",
                           highlightthickness=2, highlightbackground="#ddd")
    right_frame.pack(side="right", fill="y", padx=10, pady=10)

    # ---------- SEARCH BAR ----------
    tk.Label(
        right_frame, text="Search Items", font=("Segoe UI", 14, "bold"),
        bg="#ffffff", fg=TEXT_COLOR
    ).pack(pady=(20, 5))

    search_var = tk.StringVar()
    search_entry = tk.Entry(
        right_frame,
        textvariable=search_var,
        font=("Segoe UI", 12),
        width=25,
        relief="solid",
        bd=2,
        justify="center"
    )
    search_entry.pack(pady=(0, 10))

    # ---------- STYLED BUTTON HELPER ----------
    def styled_button(parent, text, command=None, color=PRIMARY_COLOR, icon=None):
        return tk.Button(
            parent, text=f"{icon or ''} {text}",
            bg=color, fg="white",
            font=("Segoe UI", 12, "bold"),
            width=22, height=2,
            relief="flat", cursor="hand2",
            activebackground=ACCENT_COLOR, activeforeground="black",
            command=command
        )

    # ---------- RIGHT BUTTONS ----------
    styled_button(right_frame, "🔍 Search", lambda: load_items(search_var.get())).pack(pady=10)
    styled_button(right_frame, "🛍 Add Selected to Cart", lambda: add_selected_to_cart()).pack(pady=10)
    styled_button(right_frame, "🛒 My Cart", lambda: open_cart_window(win, user)).pack(pady=10)
    styled_button(right_frame, "⬅ Back", lambda: [win.destroy(), open_borrow_items(None, user)]).pack(pady=10)
    selected_items = []

    # ---------- LOAD ITEMS ----------
    def load_items(search_term=""):
        for w in store_frame.winfo_children():
            w.destroy()
        selected_items.clear()

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

# ✅ Different query logic for consumables vs other categories
        if category.lower() == "consumables":
            query = """
                SELECT 
                    name,
                    category,
                    SUM(stock) AS stock,          -- Fix for consumables
                    MIN(status) AS status,
                    MIN(image_path) AS image_path
                FROM items
                WHERE category=%s 
                AND status IN ('available', 'partially_reserved')
                GROUP BY name, category
                ORDER BY name ASC
            """
        else:
            query = """
                SELECT 
                    name,
                    category,
                    COUNT(*) AS stock,            -- Keep original logic for others
                    MIN(status) AS status,
                    MIN(image_path) AS image_path
                FROM items
                WHERE category=%s 
                AND status IN ('available', 'partially_reserved')
                GROUP BY name, category
                ORDER BY name ASC
            """

        params = [category]
        if search_term:
            query = query.replace("ORDER BY", "HAVING name LIKE %s ORDER BY")
            params.append(f"%{search_term}%")

        cursor.execute(query, params)
        items = cursor.fetchall()
        cursor.close()
        conn.close()

        if not items:
            tk.Label(
                store_frame,
                text="No items found.",
                font=("Segoe UI", 16, "italic"),
                bg="#ffffff",
                fg="#800000"  # Maroon text for empty message
            ).pack(pady=50)
            return

        # ---------- COLOR SCHEME ----------
        PRIMARY_COLOR = "#800000"   # Maroon
        ACCENT_COLOR = "#510400"    # Gold
        BG_COLOR = "#ffffff"        # White
        BORDER_COLOR = "#dcdde1"

        cols = 6
        for idx, item in enumerate(items):
            # Determine stock and availability
            stock = int(item["stock"] or 0)
            available = stock > 0

            # ---------- CARD ----------
            card = tk.Frame(
                store_frame,
                bg=BG_COLOR if available else "#f0f0f0",
                bd=0,
                relief="solid",
                padx=15,
                pady=15,
                highlightthickness=3,
                highlightbackground=BORDER_COLOR if available else "#c0c0c0"
            )
            card.grid(row=idx // cols, column=idx % cols, padx=25, pady=25)

            # ---------- IMAGE ----------
            base_dir = os.path.dirname(os.path.abspath(__file__))
            img_dir = os.path.join(base_dir, "images")
            img_path = os.path.join(img_dir, item.get("image_path") or "default.png")

            try:
                img = Image.open(img_path).resize((130, 130))
                photo = ImageTk.PhotoImage(img)
            except Exception as e:
                print(f"[Warning] Could not load image for {item['name']}: {e}")
                placeholder = Image.new("RGB", (130, 130), "#dcdde1")  # soft gray fallback
                photo = ImageTk.PhotoImage(placeholder)

            img_label = tk.Label(card, image=photo, bg=BG_COLOR if available else "#f0f0f0")
            img_label.image = photo
            img_label.pack(pady=5)

            # ---------- ITEM INFO ----------
            name_label = tk.Label(
                card,
                text=item["name"],
                font=("Segoe UI", 13, "bold"),
                bg=BG_COLOR if available else "#f0f0f0",
                fg=PRIMARY_COLOR if available else "#a0a0a0"
            )
            name_label.pack()

            stock_label = tk.Label(
                card,
                text=f"Stock: {stock}",
                font=("Segoe UI", 10),
                bg=BG_COLOR if available else "#f0f0f0",
                fg="#2c3e50" if available else "#b0b0b0"
            )
            stock_label.pack(pady=5)
            # ---------- OUT OF STOCK LABEL ----------
            if stock <= 0:
                out_label = tk.Label(
                    card,
                    text="OUT OF STOCK",
                    font=("Segoe UI", 11, "bold"),
                    fg="#b22222",   # 🔴 softer maroon-red tone
                    bg="#f0f0f0",
                    anchor="center",
                    justify="center"
                )
                out_label.pack(pady=(2, 8))

            # ---------- TOUCH QUANTITY STEPPER ----------
            qty_var = tk.StringVar(value="1")
            if available:
                create_quantity_stepper(card, qty_var, stock, bg=BG_COLOR).pack(pady=5)

            # ---------- SELECTION LOGIC ----------
            selected_state = {"selected": False}

            def toggle_select(event, c=card, it=item, qv=qty_var, st=selected_state, is_avail=available):
                if not is_avail:
                    return
                if not st["selected"]:
                    c.config(highlightbackground=ACCENT_COLOR)
                    st["selected"] = True
                    selected_items.append({
                        "name": it["name"],
                        "qty": qv,
                        "selected": True
                    })
                else:
                    c.config(highlightbackground=BORDER_COLOR)
                    st["selected"] = False
                    selected_items[:] = [s for s in selected_items if s["name"] != it["name"]]

        # ---------- BIND EVENTS ----------
            if available:
                # ✅ Bind clicks only for available items
                card.bind("<Button-1>", toggle_select)
                for child in card.winfo_children():
                    child.bind("<Button-1>", toggle_select)


    # ---------- ADD SELECTED TO CART ----------
    def add_selected_to_cart():
        chosen = [i for i in selected_items if i["selected"]]
        if not chosen:
            messagebox.showwarning("No Selection", "Please select at least one item.", parent=win)
            return

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        added_count = 0

        for i in chosen:
            item_name = i["name"]
            qty = int(i["qty"].get())

            # ✅ Special handling for Consumables
            if category.lower() == "consumables":
                # Fetch the single consumable record
                cursor.execute("""
                    SELECT id FROM items 
                    WHERE name=%s AND category=%s
                    LIMIT 1
                """, (item_name, category))
                row = cursor.fetchone()

                if not row:
                    messagebox.showerror("Error", f"Item '{item_name}' not found in database.", parent=win)
                    continue

                item_id = row["id"]

                # ✅ Check if item already exists in the cart for this user
                cursor.execute("""
                    SELECT id, quantity FROM cart
                    WHERE user_id=%s AND item_id=%s
                    LIMIT 1
                """, (user["id"], item_id))
                existing = cursor.fetchone()

                if existing:
                    # ✅ Update the quantity (add to existing)
                    new_qty = int(existing["quantity"]) + qty
                    cursor.execute("""
                        UPDATE cart
                        SET quantity = %s, added_at = NOW()
                        WHERE id = %s
                    """, (new_qty, existing["id"]))
                else:
                    # ✅ Insert as new record
                    cursor.execute("""
                        INSERT INTO cart (user_id, item_id, quantity, added_at)
                        VALUES (%s, %s, %s, NOW())
                    """, (user["id"], item_id, qty))

                added_count += qty

            else:
                # ✅ Keep existing logic for Equipment / Networking
                cursor.execute("""
                    SELECT id FROM items 
                    WHERE name=%s AND status IN ('available', 'partially_reserved')
                    LIMIT %s
                """, (item_name, qty))
                ids = cursor.fetchall()

                for row in ids:
                    cursor.execute("""
                        INSERT INTO cart (user_id, item_id, quantity, added_at)
                        VALUES (%s, %s, 1, NOW())
                    """, (user["id"], row["id"]))
                    added_count += 1

        conn.commit()
        cursor.close()
        conn.close()
        messagebox.showinfo("Success", f"{added_count} item(s) added to cart successfully!", parent=win)
        load_items()


    load_items()


# ---------------- MY CART ---------------- #
def open_cart_window(parent_win, user):
    """Display user's cart with quantity, remove, and borrow controls."""
    import tkinter as tk
    from tkinter import ttk, messagebox
    from db import get_connection
    import os
    from PIL import Image, ImageTk

    # ===== COLOR PALETTE =====
    PRIMARY_COLOR = "#800000"
    ACCENT_COLOR = "#0b4bff"
    BG_COLOR = "#f7e8f5"
    PANEL_COLOR = "#fff1fb"
    CARD_COLOR = "#ffffff"
    TEXT_COLOR = "#1f1722"
    MUTED_COLOR = "#6f6474"
    DANGER_COLOR = "#800000"

    # ===== WINDOW SETUP =====
    cart_win = tk.Toplevel(parent_win)
    cart_win.title(f"🛒 My Cart - {user.get('name', '')}")
    cart_win.attributes("-fullscreen", True)
    cart_win.configure(bg=BG_COLOR)

    # ===== HEADER =====
    header = tk.Frame(cart_win, bg=PRIMARY_COLOR)
    header.pack(fill="x")
    tk.Label(
        header,
        text=f"🛒 My Cart - {user.get('name', '')}",
        font=("Segoe UI", 20, "bold"),
        bg=PRIMARY_COLOR,
        fg="white",
        pady=12
    ).pack()

    # ===== BODY =====
    body = tk.Frame(cart_win, bg=BG_COLOR)
    body.pack(fill="both", expand=True, padx=20, pady=10)

    # LEFT SIDE (Scrollable Items)
    left = tk.Frame(body, bg=BG_COLOR)
    left.pack(side="left", fill="both", expand=True)

    canvas = tk.Canvas(left, bg=BG_COLOR, highlightthickness=0)
    scrollbar = ttk.Scrollbar(left, orient="vertical", command=canvas.yview)
    list_frame = tk.Frame(canvas, bg=BG_COLOR)
    canvas.create_window((0, 0), window=list_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    list_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # RIGHT SIDE (Summary + Buttons)
    right = tk.Frame(body, width=300, bg=PANEL_COLOR)
    right.pack(side="left", fill="y", before=left)
    right.pack_propagate(False)

    brand = tk.Frame(right, bg=PANEL_COLOR)
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg=PANEL_COLOR, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=PANEL_COLOR, fg=ACCENT_COLOR, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(right, text="Cart Tools", bg=PANEL_COLOR, fg=ACCENT_COLOR, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(0, 12))

    summary_label = tk.Label(
        right,
        text="0 selected — Total quantity: 0",
        font=("Arial", 12, "bold"),
        bg=PANEL_COLOR,
        fg=TEXT_COLOR
    )
    summary_label.pack(fill="x", padx=24, pady=(0, 18))

    # ===== STYLED BUTTON FUNCTION =====
    def styled_button(parent, text, color=PANEL_COLOR, cmd=None, fg=TEXT_COLOR):
        return tk.Button(
            parent,
            text=text,
            bg=color,
            fg=fg,
            font=("Arial", 15, "bold"),
            width=20,
            height=2,
            relief="flat",
            bd=0,
            anchor="w",
            padx=24,
            cursor="hand2",
            activebackground="#ead7ef",
            activeforeground=ACCENT_COLOR,
            command=cmd
        )

    selected = {}
    select_all_state = tk.BooleanVar(value=False)
    visible_cart_items = {}

    # ===== SUMMARY UPDATE =====
    def update_summary():
        total_selected = 0
        total_qty = 0
        for cid, info in selected.items():
            val = info["var"]
            checked = val.get() if hasattr(val, "get") else val
            if checked:
                qty_val = info["qty"]
                qty = int(qty_val.get()) if hasattr(qty_val, "get") else int(qty_val)
                total_selected += 1
                total_qty += qty
        summary_label.config(text=f"{total_selected} selected — Total quantity: {total_qty}")

        # Update select all button appearance
        if selected:
            all_selected = all(
                (info["var"].get() if hasattr(info["var"], "get") else info["var"])
                for info in selected.values()
            )
        else:
            all_selected = False
        select_all_state.set(all_selected)
        toggle_select_btn.config(
            text="Unselect All" if all_selected else "Select All",
            bg="#d9c7ff" if all_selected else PANEL_COLOR,
            fg=ACCENT_COLOR if all_selected else TEXT_COLOR
        )

    # ===== LOAD CART =====
    def load_cart():
        nonlocal selected, visible_cart_items
        selected = {}
        visible_cart_items = {}
        for w in list_frame.winfo_children():
            w.destroy()
        update_summary()

        conn = get_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.", parent=cart_win)
            return

        cur = conn.cursor(dictionary=True)
        cur.execute("""
        SELECT 
            MIN(c.id) AS cart_id,
            MIN(i.id) AS item_id,
            i.name,
            i.category,
            i.image_path,
            SUM(c.quantity) AS quantity,
            CASE 
                WHEN i.category = 'Consumables' THEN 
                    (SELECT SUM(stock) FROM items AS ii WHERE ii.name = i.name AND ii.category = i.category)
                ELSE 
                    (SELECT COUNT(*) FROM items AS ii 
                    WHERE ii.name = i.name AND ii.category = i.category
                    AND ii.status IN ('available', 'partially_reserved'))
            END AS stock
        FROM cart c
        JOIN items i ON c.item_id = i.id
        WHERE c.user_id = %s
        GROUP BY i.name, i.category, i.image_path
        ORDER BY i.name ASC
    """, (user["id"],))
        rows = cur.fetchall()
        cur.close()
        conn.close()

        if not rows:
            tk.Label(list_frame, text="Your cart is empty.", font=("Segoe UI", 14, "italic"),
                     bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=30)
            return

        for r in rows:
            cart_id = r["cart_id"]
            name = r["name"]
            stock = int(r["stock"] or 0)
            qty = int(r["quantity"] or 1)
            img_file = r["image_path"]
            available = stock > 0

            # CARD
            card = tk.Frame(
                list_frame,
                bg=BG_COLOR if available else PANEL_COLOR,
                relief="solid",
                padx=10,
                pady=10,
                highlightthickness=3,
                highlightbackground="#DCDCDC"
            )
            card.pack(fill="x", pady=6, padx=8)

            # LEFT IMAGE
            leftc = tk.Frame(card, bg=BG_COLOR)
            leftc.pack(side="left", padx=8, pady=8)
            base_dir = os.path.dirname(os.path.abspath(__file__))
            img_path = os.path.join(base_dir, "images", img_file or "default.png")
            try:
                img = Image.open(img_path).resize((80, 80))
                photo = ImageTk.PhotoImage(img)
            except Exception:
                placeholder = Image.new("RGB", (80, 80), "gray")
                photo = ImageTk.PhotoImage(placeholder)
            thumbnail = tk.Label(leftc, image=photo, bg=BG_COLOR)
            thumbnail.image = photo
            thumbnail.pack()

            # CENTER
            center = tk.Frame(card, bg=BG_COLOR)
            center.pack(side="left", fill="x", expand=True, padx=10)
            tk.Label(center, text=name, font=("Segoe UI", 12, "bold"),
                     bg=BG_COLOR, fg=TEXT_COLOR, anchor="w").pack(fill="x")
            tk.Label(center, text=f"Stock: {stock}  |  In Cart: {qty}",
                     bg=BG_COLOR, fg="#145A32" if available else "#A10000",
                     font=("Segoe UI", 10), anchor="w").pack(fill="x", pady=(3, 0))

            # RIGHT
            rightc = tk.Frame(card, bg=BG_COLOR)
            rightc.pack(side="right", padx=10, pady=8)
            qty_var = tk.StringVar(value=str(qty))
            create_quantity_stepper(rightc, qty_var, stock, command=update_summary, bg=BG_COLOR).pack(side="left", padx=5)
            if available:
                visible_cart_items[cart_id] = {"qty": qty_var, "item_id": r["item_id"], "name": name, "category": r["category"]}

            def remove_this(cid=cart_id, n=name, cat=r["category"]):
                if not messagebox.askyesno("Confirm", f"Remove {n}?", parent=cart_win):
                    return
                conn = get_connection()
                if conn:
                    cur2 = conn.cursor()
                    cur2.execute("""
                        DELETE FROM cart
                        WHERE user_id = %s
                        AND item_id IN (
                            SELECT id FROM items WHERE name = %s AND category = %s
                        )
                    """, (user["id"], n, cat))
                    conn.commit()
                    cur2.close()
                    conn.close()
                load_cart()

            tk.Button(rightc, text="Remove", bg=DANGER_COLOR, fg="white",
                      font=("Segoe UI", 10, "bold"), relief="flat",
                      activebackground=ACCENT_COLOR, activeforeground=PRIMARY_COLOR,
                      command=remove_this).pack(side="left", padx=6)

            # SELECTION
            selected_state = {"selected": False}
            def toggle_select(event=None, c=card, cid=cart_id, qv=qty_var, n=name, cat=r["category"]):
                if not available:
                    return
                if not selected_state["selected"]:
                    c.config(highlightbackground=ACCENT_COLOR)
                    selected_state["selected"] = True
                    selected[cid] = {"var": True, "qty": qv, "item_id": r["item_id"], "name": n, "category": cat}
                else:
                    c.config(highlightbackground="#DCDCDC")
                    selected_state["selected"] = False
                    if cid in selected:
                        del selected[cid]
                update_summary()

            if available:
                card.bind("<Button-1>", toggle_select)
                for child in card.winfo_children():
                    child.bind("<Button-1>", toggle_select)

            update_summary()

            # ✅ Hover effect (for desktop)
            def on_hover(event, c=card):
                if available and not selected_state["selected"]:
                    c.config(highlightbackground="#a3e4a7")

            def on_leave(event, c=card):
                if available and not selected_state["selected"]:
                    c.config(highlightbackground="#dcdde1")

            if available:
                card.bind("<Enter>", on_hover)
                card.bind("<Leave>", on_leave)

        update_summary()


    def toggle_select_all():
        new_state = not select_all_state.get()
        select_all_state.set(new_state)
        for widget in list_frame.winfo_children():
            if isinstance(widget, tk.Frame):
                widget.config(highlightbackground=ACCENT_COLOR if new_state else "#DCDCDC")
        selected.clear()
        if new_state:
            for cart_id, info in visible_cart_items.items():
                selected[cart_id] = {
                    "var": True,
                    "qty": info["qty"],
                    "item_id": info["item_id"],
                    "name": info["name"],
                    "category": info["category"]
                }
        update_summary()

    def request_borrow():
        chosen = [
            info for _, info in selected.items()
            if (info["var"].get() if hasattr(info["var"], "get") else info["var"])
        ]
        if not chosen:
            messagebox.showwarning("No selection", "Select items to request borrow.", parent=cart_win)
            return

        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        added = 0
        invalid_rows = []
        valid_rows = []

        try:
            # 1️⃣ VALIDATE EACH CART ENTRY SEPARATELY
            for row_key, info in selected.items():

                is_selected = info["var"].get() if hasattr(info["var"], "get") else info["var"]
                if not is_selected:
                    continue

                qty_requested = int(info["qty"].get())
                base_item_id = info["item_id"]

                # Fetch the base item (for name, category)
                cur.execute("SELECT name, category FROM items WHERE id=%s", (base_item_id,))
                base_item = cur.fetchone()

                if not base_item:
                    invalid_rows.append(f"Unknown item ID {base_item_id}")
                    continue

                item_name = base_item["name"]
                category = base_item["category"].lower()

                # ==================================================================================
                # 2️⃣ CONSUMABLES — handled normally (use stock from that item)
                # ==================================================================================
                if category == "consumables":
                    cur.execute("SELECT stock FROM items WHERE id=%s", (base_item_id,))
                    item = cur.fetchone()
                    stock = item["stock"]

                    if qty_requested > stock:
                        invalid_rows.append(f"{item_name} — Requested {qty_requested}, Available {stock}")
                        continue

                    valid_rows.append(("consumable", base_item_id, qty_requested, item_name))
                    continue

                # ==================================================================================
                # 3️⃣ ELECTRONICS / NETWORKING — MUST FETCH MULTIPLE ITEM IDs
                # ==================================================================================
                cur.execute("""
                    SELECT id FROM items
                    WHERE name=%s AND status IN ('available','partially_reserved')
                    LIMIT %s
                """, (item_name, qty_requested))
                available_ids = [row["id"] for row in cur.fetchall()]

                if len(available_ids) < qty_requested:
                    invalid_rows.append(
                        f"{item_name} — Requested {qty_requested}, Available {len(available_ids)}"
                    )
                    continue

                # Mark as valid — store list of actual item_ids
                valid_rows.append(("equipment", available_ids, qty_requested, item_name))

            # ==================================================================================
            # 4️⃣ IF ALL INVALID → STOP
            # ==================================================================================
            if not valid_rows:
                messagebox.showerror(
                    "Borrow Request Failed",
                    "No items were sent because these entries exceed stock:\n\n" +
                    "\n".join(f"❌ {row}" for row in invalid_rows),
                    parent=cart_win
                )
                return

            # ==================================================================================
            # 5️⃣ INSERT ONLY VALID REQUESTS
            # ==================================================================================
            for entry_type, data, qty, name in valid_rows:

                if entry_type == "consumable":
                    item_id = data
                    for _ in range(qty):
                        cur.execute("""
                            INSERT INTO transactions (user_id, item_id, type, status, created_at)
                            VALUES (%s, %s, 'borrow', 'pending', NOW())
                        """, (user["id"], item_id))
                        added += 1

                    cur.execute("DELETE FROM cart WHERE user_id=%s AND item_id=%s",
                                (user["id"], item_id))

                else:  # equipment: list of item_ids
                    item_ids = data
                    for item_id in item_ids:
                        cur.execute("""
                            INSERT INTO transactions (user_id, item_id, type, status, created_at)
                            VALUES (%s, %s, 'borrow', 'pending', NOW())
                        """, (user["id"], item_id))
                        added += 1

                    # remove each equipment item from cart
                    for item_id in item_ids:
                        cur.execute("DELETE FROM cart WHERE user_id=%s AND item_id=%s",
                                    (user["id"], item_id))

            conn.commit()

            # ==================================================================================
            # 6️⃣ SUCCESS MESSAGE
            # ==================================================================================
            msg = f"{added} item(s) sent for approval.\n"
            if invalid_rows:
                msg += "\nThe following entries were NOT sent:\n"
                msg += "\n".join(f"❌ {x}" for x in invalid_rows)

            messagebox.showinfo("Borrow Request", msg, parent=cart_win)
            load_cart()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Borrow request failed: {e}", parent=cart_win)

        finally:
            cur.close()
            conn.close()



    def remove_selected():
        to_remove = [cid for cid, info in selected.items() if info.get("var") and (info["var"].get() if hasattr(info["var"], "get") else info["var"])]
        if not to_remove:
            messagebox.showinfo("Notice", "Select items to remove first.", parent=cart_win)
            return
        conn = get_connection()
        cur = conn.cursor()
        for cid in to_remove:
            info = selected[cid]
            cur.execute("""
                DELETE FROM cart
                WHERE user_id = %s
                AND item_id IN (
                    SELECT id FROM items WHERE name = %s AND category = %s
                )
            """, (user["id"], info["name"], info["category"]))
        conn.commit()
        cur.close()
        conn.close()
        load_cart()

    def clear_all():
        if not messagebox.askyesno("Clear All", "Remove all items from your cart?", parent=cart_win):
            return
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM cart WHERE user_id = %s", (user["id"],))
        conn.commit()
        cur.close()
        conn.close()
        load_cart()

    # ===== BUTTONS =====
    # ===== BUTTONS =====
    toggle_select_btn = styled_button(right, "Select All", cmd=toggle_select_all)
    toggle_select_btn.pack(fill="x", padx=20, pady=6)
    styled_button(right, "Send Borrow Request", cmd=request_borrow).pack(fill="x", padx=20, pady=6)
    styled_button(right, "Remove Selected", cmd=remove_selected).pack(fill="x", padx=20, pady=6)
    styled_button(right, "Clear All", cmd=clear_all).pack(fill="x", padx=20, pady=6)

    # Faculty Extras
    if "faculty" in user.get("role", "").lower():
        try:
            from faculty_dashboard import open_reserve_cart
            styled_button(right, "Reserve Cart", cmd=lambda: [cart_win.destroy(), open_reserve_cart(parent_win, user)]).pack(fill="x", padx=20, pady=6)
        except ImportError:
            print("[Warning] Could not import open_reserve_cart.")

    footer = tk.Frame(right, bg=PANEL_COLOR)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    styled_button(footer, "Close", PRIMARY_COLOR, cart_win.destroy, "white").pack(fill="x")
    load_cart()


def open_return_items(root, user):
    import tkinter as tk
    from tkinter import ttk, messagebox
    from db import get_connection
    import os
    from PIL import Image, ImageTk

    # ====== COLOR PALETTE ======
    PRIMARY_COLOR = "#800000"   # Maroon
    ACCENT_COLOR = "#510400"    # Gold
    BG_COLOR = "#FFFFFF"        # White
    TEXT_COLOR = "#800000"
    SUBTEXT_COLOR = "#7f8c8d"
    BORDER_DEFAULT = "#dcdde1"

    # ====== WINDOW SETUP ======
    return_win = tk.Toplevel()
    return_win.title("Return Items")
    return_win.attributes("-fullscreen", True)
    return_win.configure(bg=BG_COLOR)

    # ====== HEADER ======
    header = tk.Frame(return_win, bg=PRIMARY_COLOR)
    header.pack(fill="x")

    tk.Label(
        header,
        text="📦 Return Borrowed Items",
        font=("Segoe UI", 26, "bold"),
        bg=PRIMARY_COLOR,
        fg="white",
        pady=15
    ).pack(side="left", padx=30)

    # ====== BODY FRAME ======
    body_frame = tk.Frame(return_win, bg=BG_COLOR)
    body_frame.pack(fill="both", expand=True)

    # ====== LEFT SIDE (ITEM GRID) ======
    canvas = tk.Canvas(body_frame, bg=BG_COLOR, highlightthickness=0)
    scrollbar = ttk.Scrollbar(body_frame, orient="vertical", command=canvas.yview)
    store_frame = tk.Frame(canvas, bg=BG_COLOR)
    canvas.create_window((0, 0), window=store_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    store_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    
    canvas.bind("<Button-1>", lambda e: "break")  # ✅ stops the canvas from stealing clicks

    # ====== LEFT PANEL (BUTTONS) ======
    side_bg = "#fff1fb"
    side_text = "#1f1722"
    side_accent = "#0b4bff"
    right_panel = tk.Frame(body_frame, width=300, bg=side_bg)
    right_panel.pack(side="left", fill="y")
    right_panel.pack_propagate(False)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    brand = tk.Frame(right_panel, bg=side_bg)
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg=side_bg, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=side_bg, fg=side_accent, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(right_panel, text="Return Tools", bg=side_bg, fg=side_accent, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(0, 18))

    # Utility: Styled buttons
    def styled_button(parent, text, color=side_bg, command=None, icon=None, fg=side_text):
        return tk.Button(
            parent,
            text=f"{icon or ''} {text}",
            bg=color,
            fg=fg,
            font=("Arial", 15, "bold"),
            width=20,
            height=2,
            relief="flat",
            bd=0,
            anchor="w",
            padx=24,
            cursor="hand2",
            activebackground="#ead7ef",
            activeforeground=side_accent,
            command=command
        )

    # Global selection list
    selected_items = []
    selected_by_trans_id = {}
    card_by_trans_id = {}
    all_selected_state = tk.BooleanVar(value=False)
    last_borrowed_snapshot = {"value": None}

    # ====== LOAD BORROWED ITEMS ======
    def load_borrowed():
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.id AS trans_id, i.id AS item_id, i.name, i.image_path, t.created_at, t.status
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s AND t.status='released' AND i.category != 'Consumables'
            ORDER BY t.created_at DESC
        """, (user["id"],))
        borrowed = cursor.fetchall()
        cursor.close()
        conn.close()

        snapshot = tuple(
            (item["trans_id"], item["item_id"], item["name"], item.get("image_path"), item["created_at"], item["status"])
            for item in borrowed
        )
        if snapshot == last_borrowed_snapshot["value"]:
            return
        last_borrowed_snapshot["value"] = snapshot

        for w in store_frame.winfo_children():
            w.destroy()
        selected_items.clear()
        selected_by_trans_id.clear()
        card_by_trans_id.clear()
        all_selected_state.set(False)

        if not borrowed:
            tk.Label(
                store_frame,
                text="No released items to return yet.",
                font=("Segoe UI", 18, "italic"),
                bg=BG_COLOR,
                fg=SUBTEXT_COLOR
            ).pack(pady=80)
            return

        columns = 4
        for i, item in enumerate(borrowed):
            card = tk.Frame(
                store_frame,
                bg=BG_COLOR,
                bd=2,
                relief="solid",
                highlightthickness=2,
                highlightbackground=BORDER_DEFAULT
            )
            card.grid(row=i // columns, column=i % columns, padx=20, pady=20)
            card_by_trans_id[item["trans_id"]] = card

            # Load image safely
            img_path = os.path.join("images", item.get("image_path") or "default.png")
            try:
                img = Image.open(img_path).resize((150, 150))
                photo = ImageTk.PhotoImage(img)
            except:
                photo = ImageTk.PhotoImage(Image.new("RGB", (150, 150), "gray"))

            img_label = tk.Label(card, image=photo, bg=BG_COLOR)
            img_label.image = photo
            img_label.pack(pady=10)

            # Item info
            tk.Label(
                card, text=item["name"],
                font=("Segoe UI", 14, "bold"),
                bg=BG_COLOR,
                fg=TEXT_COLOR
            ).pack()

            tk.Label(
                card, text=f"Released: {item['created_at']:%Y-%m-%d}",
                font=("Segoe UI", 11),
                bg=BG_COLOR,
                fg=SUBTEXT_COLOR
            ).pack(pady=5)

            tk.Label(
                card, text=f"Status: {item['status'].capitalize()}",
                font=("Segoe UI", 11, "bold"),
                bg=BG_COLOR,
                fg="#16a085"
            ).pack(pady=5)

            # --- Selection behavior ---
            def toggle_select(event=None, c=card, data=item):
                trans_id = data["trans_id"]
                if trans_id not in selected_by_trans_id:
                    c.config(highlightbackground=PRIMARY_COLOR)
                    selected_by_trans_id[trans_id] = data
                else:
                    c.config(highlightbackground=BORDER_DEFAULT)
                    del selected_by_trans_id[trans_id]

                selected_items[:] = list(selected_by_trans_id.values())
                all_selected_state.set(bool(card_by_trans_id) and len(selected_by_trans_id) == len(card_by_trans_id))
                select_all_btn.config(text="Unselect All" if all_selected_state.get() else "Select All")

            # Bind click to select/deselect
            card.bind("<Button-1>", toggle_select)
            for child in card.winfo_children():
                child.bind("<Button-1>", toggle_select)

    # ====== SELECT ALL / UNSELECT ALL ======
    def toggle_select_all():
        nonlocal selected_items
        if all_selected_state.get():
            # Unselect all
            all_selected_state.set(False)
            for card in card_by_trans_id.values():
                card.config(highlightbackground=BORDER_DEFAULT)
            selected_by_trans_id.clear()
            selected_items.clear()
        else:
            # Select all
            all_selected_state.set(True)
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT t.id AS trans_id, i.id AS item_id, i.name, i.image_path, t.created_at, t.status
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                WHERE t.user_id=%s AND t.status='released' AND i.category != 'Consumables'
            """, (user["id"],))
            selected_by_trans_id.clear()
            for item in cursor.fetchall():
                selected_by_trans_id[item["trans_id"]] = item
            selected_items = list(selected_by_trans_id.values())
            cursor.close()
            conn.close()
            for card in card_by_trans_id.values():
                card.config(highlightbackground=PRIMARY_COLOR)

        select_all_btn.config(
            text="Unselect All" if all_selected_state.get() else "Select All"
        )

    # ====== SEND RETURN REQUEST ======
    def send_return_request():
        if not selected_items:
            messagebox.showinfo("No Selection", "Please select at least one item to return.", parent=return_win)
            return

        confirm = messagebox.askyesno("Confirm Return", f"Send return request for {len(selected_items)} item(s)?", parent=return_win)
        if not confirm:
            return

        conn = get_connection()
        cursor = conn.cursor()
        try:
            for i in selected_items:
                    cursor.execute("""
                        INSERT INTO transactions (user_id, item_id, type, status, created_at)
                        VALUES (%s, %s, 'return', 'pending', NOW())
                    """, (user["id"], i["item_id"]))
                    conn.commit()

                    # Mark the original borrow record as return_pending
                    cursor.execute("""
                        UPDATE transactions
                        SET status = 'return_pending',
                            updated_at = NOW()
                        WHERE id = %s
                    """, (i["trans_id"],))
                    conn.commit()

                    messagebox.showinfo(
                        "Success",
                        f"Return request for '{i['name']}' has been sent to the admin.",
                        parent=return_win
                    )
                    load_borrowed()  # refresh list after request

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to send return requests: {e}", parent=return_win)
        finally:
            cursor.close()
            conn.close()

    # ====== AUTO REFRESH ======
    def auto_refresh():
        load_borrowed()
        return_win.after(10000, auto_refresh)

    # ====== LEFT PANEL BUTTONS ======
    styled_button(right_panel, "Refresh", command=load_borrowed).pack(fill="x", padx=20, pady=6)
    select_all_btn = styled_button(right_panel, "Select All", command=toggle_select_all)
    select_all_btn.pack(fill="x", padx=20, pady=6)
    styled_button(right_panel, "Send Return Request", command=send_return_request).pack(fill="x", padx=20, pady=6)
    footer = tk.Frame(right_panel, bg=side_bg)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)

    def back_to_dashboard():
        return_win.destroy()
        if root and root.winfo_exists():
            root.deiconify()
            root.lift()
            return
        if str(user.get("role", "")).lower() == "faculty":
            from faculty_dashboard import open_faculty_dashboard
            open_faculty_dashboard(root, user)
        else:
            open_user_dashboard(root, user)

    styled_button(footer, "Back", PRIMARY_COLOR, back_to_dashboard, fg="white").pack(fill="x")

    # ====== INITIAL LOAD ======
    load_borrowed()
    auto_refresh()


# ---------------- HISTORY (Borrow + Return) ---------------- #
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

    notebook = ttk.Notebook(hist_win)
    notebook.pack(fill="both", expand=True, padx=20, pady=20)

    # Borrow History
    borrow_frame = tk.Frame(notebook, bg="#ecf0f1")
    notebook.add(borrow_frame, text="Borrow History")

    cols = ("id", "item", "status", "created_at")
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
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        status_labels = {
            "pending": "⏳ Pending Approval",
            "approved": "✅ Approved",
            "rejected": "❌ Rejected",
            "released": "📦 Released",
            "borrowed": "🔧 Borrowed",
            "returned": "↩ Returned",
            "return_pending": "🕓 Return Pending",
            "return_approved": "✔ Return Approved",
            "return_rejected": "❌ Return Rejected"
        }

        if not rows:
            borrow_tree.insert("", "end", values=("", "No borrow history available", "", ""))
            return

        for r in rows:
            status_display = status_labels.get(r["status"], r["status"].capitalize())
            borrow_tree.insert("", "end", values=(r["id"], r["name"], status_display, r["created_at"]))

    load_borrow_history()

    # Return History
    return_frame = tk.Frame(notebook, bg="#ecf0f1")
    notebook.add(return_frame, text="Return History")

    cols = ("id", "item", "status", "created_at")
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
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        status_labels = {
            "pending": "⏳ Pending Approval",
            "approved": "✅ Approved",
            "rejected": "❌ Rejected",
            "released": "📦 Released",
            "borrowed": "🔧 Borrowed",
            "returned": "↩ Returned",
            "return_pending": "🕓 Return Pending",
            "return_approved": "✔ Return Approved",
            "return_rejected": "❌ Return Rejected"
        }
        
        if not rows:
            return_tree.insert("", "end", values=("", "No return history available", "", ""))
            return

        for r in rows:
            status_display = status_labels.get(r["status"], r["status"].capitalize())
            return_tree.insert("", "end", values=(r["id"], r["name"], status_display, r["created_at"]))

    load_return_history()


    tk.Button(hist_win, text="⬅ Back", bg="#800000", fg="white",
              font=("Arial", 14, "bold"), width=20,
              command=hist_win.destroy).pack(pady=15)


# ---------------- REDESIGNED BORROW SCREENS OVERRIDE ---------------- #
BORROW_PRIMARY = "#800000"
BORROW_ACCENT = "#0b4bff"
BORROW_BG = "#f7e8f5"
BORROW_PANEL = "#fff7ff"
BORROW_SIDEBAR = "#fff1fb"
BORROW_TEXT = "#1f1722"
BORROW_MUTED = "#6f6474"


def open_borrow_items(root, user):
    category_win = tk.Toplevel(root)
    category_win.title("Borrow Items")
    category_win.attributes("-fullscreen", True)
    category_win.configure(bg=BORROW_BG)

    shell = tk.Frame(category_win, bg=BORROW_BG)
    shell.pack(fill="both", expand=True)
    sidebar = tk.Frame(shell, bg=BORROW_SIDEBAR, width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg=BORROW_SIDEBAR)
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg=BORROW_SIDEBAR, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=BORROW_SIDEBAR, fg=BORROW_ACCENT, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="Borrow Items", bg=BORROW_SIDEBAR, fg=BORROW_ACCENT, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(0, 18))

    content = tk.Frame(shell, bg=BORROW_BG)
    content.pack(side="left", fill="both", expand=True)
    topbar = tk.Frame(content, bg=BORROW_BG, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text="Borrow Items", bg=BORROW_BG, fg=BORROW_TEXT, font=("Arial", 24, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="Select Category", bg="#ffffff", fg=BORROW_TEXT, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    main = tk.Frame(content, bg=BORROW_BG)
    main.pack(fill="both", expand=True, padx=24, pady=(0, 24))
    intro = tk.Frame(main, bg=BORROW_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    intro.pack(fill="x", pady=(0, 16))
    tk.Label(intro, text="Choose an inventory category", bg=BORROW_PANEL, fg=BORROW_TEXT, font=("Arial", 18, "bold"), anchor="w").pack(fill="x", padx=20, pady=(16, 4))
    tk.Label(intro, text="Browse available items and add selected quantities to your cart.", bg=BORROW_PANEL, fg=BORROW_MUTED, font=("Arial", 11), anchor="w").pack(fill="x", padx=20, pady=(0, 16))

    grid = tk.Frame(main, bg=BORROW_BG)
    grid.pack(fill="both", expand=True)
    for col in range(3):
        grid.grid_columnconfigure(col, weight=1)

    def category_card(label, note, column):
        card = tk.Frame(grid, bg=BORROW_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
        card.grid(row=0, column=column, sticky="nsew", padx=8, pady=8)
        tk.Label(card, text=label, bg=BORROW_PANEL, fg=BORROW_TEXT, font=("Arial", 20, "bold"), anchor="w").pack(fill="x", padx=20, pady=(22, 8))
        tk.Label(card, text=note, bg=BORROW_PANEL, fg=BORROW_MUTED, font=("Arial", 11), anchor="w", wraplength=260, justify="left").pack(fill="x", padx=20, pady=(0, 20))
        tk.Button(card, text="Open", bg=BORROW_SIDEBAR, fg=BORROW_TEXT, font=("Arial", 14, "bold"), relief="flat", bd=0, padx=24, pady=12, activebackground="#ead7ef", activeforeground=BORROW_ACCENT, command=lambda: open_category_items(category_win, user, label, root)).pack(fill="x", padx=20, pady=(0, 22))

    category_card("Electronics", "Devices, classroom equipment, and accessories.", 0)
    category_card("Networking", "Cables, routers, and connectivity tools.", 1)
    category_card("Consumables", "Supplies that can be borrowed by quantity.", 2)

    footer = tk.Frame(sidebar, bg=BORROW_SIDEBAR)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Back", bg=BORROW_PRIMARY, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=category_win.destroy).pack(fill="x")


def open_category_items(prev_win, user, category, dashboard_root=None):
    prev_win.destroy()
    win = tk.Toplevel()
    win.title(f"{category} Items")
    win.attributes("-fullscreen", True)
    win.configure(bg=BORROW_BG)

    shell = tk.Frame(win, bg=BORROW_BG)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg=BORROW_SIDEBAR, width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)
    brand = tk.Frame(sidebar, bg=BORROW_SIDEBAR)
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg=BORROW_SIDEBAR, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=BORROW_SIDEBAR, fg=BORROW_ACCENT, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="Item Tools", bg=BORROW_SIDEBAR, fg=BORROW_ACCENT, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(0, 18))
    tk.Label(sidebar, text="Search Items", bg=BORROW_SIDEBAR, fg=BORROW_TEXT, font=("Arial", 12, "bold"), anchor="w").pack(fill="x", padx=22, pady=(0, 6))
    search_var = tk.StringVar()
    search_entry = tk.Entry(sidebar, textvariable=search_var, font=("Arial", 12), relief="flat", bg="#ffffff", fg=BORROW_TEXT, highlightbackground="#d8b9e4", highlightthickness=1)
    search_entry.pack(fill="x", padx=22, pady=(0, 16), ipady=8)

    content = tk.Frame(shell, bg=BORROW_BG)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=BORROW_BG, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text=f"{category} Items", bg=BORROW_BG, fg=BORROW_TEXT, font=("Arial", 24, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="Borrow Inventory", bg="#ffffff", fg=BORROW_TEXT, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    list_panel = tk.Frame(content, bg=BORROW_BG)
    list_panel.pack(fill="both", expand=True, padx=24, pady=(0, 24))
    canvas = tk.Canvas(list_panel, bg=BORROW_BG, highlightthickness=0)
    scrollbar = ttk.Scrollbar(list_panel, orient="vertical", command=canvas.yview)
    store_frame = tk.Frame(canvas, bg=BORROW_BG)
    canvas.create_window((0, 0), window=store_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    store_frame.bind("<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    selected_items = []

    def side_button(parent, text, command, bg=BORROW_SIDEBAR, fg=BORROW_TEXT):
        return tk.Button(parent, text=text, bg=bg, fg=fg, font=("Arial", 15, "bold"), width=20, height=2, relief="flat", bd=0, anchor="w", padx=24, activebackground="#ead7ef", activeforeground=BORROW_ACCENT, command=command)

    def load_items(search_term=""):
        for widget in store_frame.winfo_children():
            widget.destroy()
        selected_items.clear()
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            if category.lower() == "consumables":
                query = """
                    SELECT name, category, SUM(stock) AS stock, MIN(status) AS status, MIN(image_path) AS image_path
                    FROM items
                    WHERE category=%s AND status IN ('available', 'partially_reserved')
                    GROUP BY name, category
                """
            else:
                query = """
                    SELECT name, category, COUNT(*) AS stock, MIN(status) AS status, MIN(image_path) AS image_path
                    FROM items
                    WHERE category=%s AND status IN ('available', 'partially_reserved')
                    GROUP BY name, category
                """
            params = [category]
            if search_term:
                query += " HAVING name LIKE %s"
                params.append(f"%{search_term}%")
            query += " ORDER BY name ASC"
            cursor.execute(query, params)
            items = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

        if not items:
            tk.Label(store_frame, text="No items found.", bg=BORROW_BG, fg=BORROW_MUTED, font=("Arial", 14, "italic")).pack(pady=50)
            return

        for index, item in enumerate(items):
            stock = int(item["stock"] or 0)
            available = stock > 0
            card_bg = "#ffffff" if available else "#f0f0f0"
            card = tk.Frame(store_frame, bg=card_bg, highlightbackground="#dcdde1", highlightthickness=2, padx=14, pady=14)
            card.grid(row=index // 4, column=index % 4, padx=12, pady=12, sticky="n")
            img_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images", item.get("image_path") or "default.png")
            try:
                img = Image.open(img_path).resize((128, 128))
                photo = ImageTk.PhotoImage(img)
            except Exception:
                photo = ImageTk.PhotoImage(Image.new("RGB", (128, 128), "#dcdde1"))
            img_label = tk.Label(card, image=photo, bg=card_bg)
            img_label.image = photo
            img_label.pack(pady=(0, 8))
            tk.Label(card, text=item["name"], bg=card_bg, fg=BORROW_TEXT if available else "#8a8a8a", font=("Arial", 12, "bold"), wraplength=150).pack()
            tk.Label(card, text=f"Stock: {stock}", bg=card_bg, fg=BORROW_MUTED, font=("Arial", 10)).pack(pady=(6, 4))
            qty_var = tk.StringVar(value="1")
            if available:
                create_quantity_stepper(card, qty_var, stock, bg=card_bg).pack(pady=(0, 4))
            else:
                tk.Label(card, text="OUT OF STOCK", bg=card_bg, fg=BORROW_PRIMARY, font=("Arial", 10, "bold")).pack(pady=(0, 4))
            selected_state = {"selected": False}

            def toggle_select(_event=None, selected_card=card, selected_item=item, selected_qty=qty_var, state=selected_state, is_available=available):
                if not is_available:
                    return
                if state["selected"]:
                    selected_card.configure(highlightbackground="#dcdde1")
                    state["selected"] = False
                    selected_items[:] = [row for row in selected_items if row["name"] != selected_item["name"]]
                else:
                    selected_card.configure(highlightbackground=BORROW_ACCENT)
                    state["selected"] = True
                    selected_items.append({"name": selected_item["name"], "qty": selected_qty, "selected": True})

            if available:
                card.bind("<Button-1>", toggle_select)
                for child in card.winfo_children():
                    child.bind("<Button-1>", toggle_select)

    def add_selected_to_cart():
        chosen = [item for item in selected_items if item["selected"]]
        if not chosen:
            messagebox.showwarning("No Selection", "Please select at least one item.", parent=win)
            return
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        added_count = 0
        try:
            for item in chosen:
                item_name = item["name"]
                qty = int(item["qty"].get())
                if category.lower() == "consumables":
                    cursor.execute("SELECT id FROM items WHERE name=%s AND category=%s LIMIT 1", (item_name, category))
                    row = cursor.fetchone()
                    if not row:
                        messagebox.showerror("Error", f"Item '{item_name}' not found in database.", parent=win)
                        continue
                    item_id = row["id"]
                    cursor.execute("SELECT id, quantity FROM cart WHERE user_id=%s AND item_id=%s LIMIT 1", (user["id"], item_id))
                    existing = cursor.fetchone()
                    if existing:
                        cursor.execute("UPDATE cart SET quantity=%s, added_at=NOW() WHERE id=%s", (int(existing["quantity"]) + qty, existing["id"]))
                    else:
                        cursor.execute("INSERT INTO cart (user_id, item_id, quantity, added_at) VALUES (%s, %s, %s, NOW())", (user["id"], item_id, qty))
                    added_count += qty
                else:
                    cursor.execute("SELECT id FROM items WHERE name=%s AND status IN ('available', 'partially_reserved') LIMIT %s", (item_name, qty))
                    for row in cursor.fetchall():
                        cursor.execute("INSERT INTO cart (user_id, item_id, quantity, added_at) VALUES (%s, %s, 1, NOW())", (user["id"], row["id"]))
                        added_count += 1
            conn.commit()
        finally:
            cursor.close()
            conn.close()
        messagebox.showinfo("Success", f"{added_count} item(s) added to cart successfully!", parent=win)
        load_items(search_var.get().strip())

    side_button(sidebar, "Search", lambda: load_items(search_var.get().strip())).pack(fill="x", padx=20, pady=6)
    side_button(sidebar, "Add Selected to Cart", add_selected_to_cart).pack(fill="x", padx=20, pady=6)
    side_button(sidebar, "My Cart", lambda: open_cart_window(win, user)).pack(fill="x", padx=20, pady=6)
    search_entry.bind("<Return>", lambda _event: load_items(search_var.get().strip()))
    footer = tk.Frame(sidebar, bg=BORROW_SIDEBAR)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    side_button(footer, "Back", lambda: [win.destroy(), open_borrow_items(dashboard_root, user)], BORROW_PRIMARY, "white").pack(fill="x")
    load_items()


# ---------------- REDESIGNED HISTORY OVERRIDE ---------------- #
def open_history(root, user):
    hist_win = tk.Toplevel(root)
    hist_win.title("History")
    hist_win.attributes("-fullscreen", True)
    hist_win.lift()
    hist_win.focus_force()
    hist_win.configure(bg=BORROW_BG)

    shell = tk.Frame(hist_win, bg=BORROW_BG)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg=BORROW_SIDEBAR, width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg=BORROW_SIDEBAR)
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg=BORROW_SIDEBAR, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=BORROW_SIDEBAR, fg=BORROW_ACCENT, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="History", bg=BORROW_SIDEBAR, fg=BORROW_ACCENT, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(0, 18))

    content = tk.Frame(shell, bg=BORROW_BG)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=BORROW_BG, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text=f"History - {user['name']}", bg=BORROW_BG, fg=BORROW_TEXT, font=("Arial", 24, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="Transaction Records", bg="#ffffff", fg=BORROW_TEXT, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    style = ttk.Style(hist_win)
    style.theme_use("default")
    style.configure("History.TNotebook", background=BORROW_BG, borderwidth=0)
    style.configure("History.TNotebook.Tab", background=BORROW_SIDEBAR, foreground=BORROW_TEXT, padding=(18, 10), font=("Arial", 11, "bold"))
    style.map("History.TNotebook.Tab", background=[("selected", "#d9c7ff")], foreground=[("selected", BORROW_ACCENT)])
    style.configure("History.Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=BORROW_TEXT, rowheight=32, font=("Arial", 10), borderwidth=0)
    style.configure("History.Treeview.Heading", background="#f4dcff", foreground=BORROW_TEXT, font=("Arial", 10, "bold"), relief="flat")
    style.map("History.Treeview", background=[("selected", "#d9c7ff")], foreground=[("selected", BORROW_TEXT)])

    notebook = ttk.Notebook(content, style="History.TNotebook")
    notebook.pack(fill="both", expand=True, padx=24, pady=(0, 24))

    def make_tree(parent):
        frame = tk.Frame(parent, bg=BORROW_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        cols = ("id", "item", "status", "created_at")
        tree = ttk.Treeview(frame, columns=cols, show="headings", style="History.Treeview")
        for col in cols:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=220, anchor="center")
        tree.pack(side="left", fill="both", expand=True, padx=14, pady=14)
        ttk.Scrollbar(frame, orient="vertical", command=tree.yview).pack(side="right", fill="y", pady=14)
        return tree

    borrow_frame = tk.Frame(notebook, bg=BORROW_BG)
    return_frame = tk.Frame(notebook, bg=BORROW_BG)
    notebook.add(borrow_frame, text="Borrow History")
    notebook.add(return_frame, text="Return History")
    borrow_tree = make_tree(borrow_frame)
    return_tree = make_tree(return_frame)

    status_labels = {
        "pending": "Pending Approval",
        "approved": "Approved",
        "rejected": "Rejected",
        "released": "Released",
        "borrowed": "Borrowed",
        "returned": "Returned",
        "return_pending": "Return Pending",
        "return_approved": "Return Approved",
        "return_rejected": "Return Rejected",
    }

    def load_history(tree, tx_type, empty_text):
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
            tree.insert("", "end", values=("", empty_text, "", ""))
            return
        for row in rows:
            tree.insert("", "end", values=(row["id"], row["name"], status_labels.get(row["status"], row["status"].capitalize()), row["created_at"]))

    load_history(borrow_tree, "borrow", "No borrow history available")
    load_history(return_tree, "return", "No return history available")

    def go_back():
        if hist_win.winfo_exists():
            hist_win.destroy()
        if root and root.winfo_exists():
            root.deiconify()
            root.attributes("-fullscreen", True)
            root.lift()
            root.focus_force()

    footer = tk.Frame(sidebar, bg=BORROW_SIDEBAR)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Back", bg=BORROW_PRIMARY, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=go_back).pack(fill="x")
    hist_win.protocol("WM_DELETE_WINDOW", go_back)


# ---------------- REDESIGNED USER DASHBOARD OVERRIDE ---------------- #
USER_DASHBOARD_UI_VERSION = "sidebar-overview-2026-04-30"


def _user_count(cursor, query, params=()):
    try:
        cursor.execute(query, params)
        row = cursor.fetchone()
        if not row:
            return 0
        return (next(iter(row.values())) if isinstance(row, dict) else row[0]) or 0
    except Exception:
        return 0


def _user_rows(cursor, query, params=()):
    try:
        cursor.execute(query, params)
        return cursor.fetchall()
    except Exception:
        return []


def _user_stats(user_id):
    stats = {
        "pending": 0,
        "released": 0,
        "returned": 0,
        "cart": 0,
        "types": {"borrow": 0, "return": 0},
        "statuses": [],
        "recent": [],
    }
    conn = get_connection()
    if not conn:
        return stats
    cursor = conn.cursor(dictionary=True)
    try:
        stats["pending"] = _user_count(cursor, "SELECT COUNT(*) AS total FROM transactions WHERE user_id=%s AND status='pending'", (user_id,))
        stats["released"] = _user_count(cursor, """
            SELECT COUNT(*) AS total
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s
            AND t.status='released'
            AND t.type IN ('borrow','reserve')
            AND i.category != 'Consumables'
        """, (user_id,))
        stats["returned"] = _user_count(cursor, """
            SELECT COUNT(*) AS total
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.user_id=%s
            AND t.status='returned'
            AND t.type IN ('borrow','reserve')
            AND i.category != 'Consumables'
        """, (user_id,))
        stats["cart"] = _user_count(cursor, "SELECT COALESCE(SUM(quantity), 0) AS total FROM cart WHERE user_id=%s", (user_id,))
        for row in _user_rows(cursor, "SELECT type, COUNT(*) AS total FROM transactions WHERE user_id=%s GROUP BY type", (user_id,)):
            if row["type"] in stats["types"]:
                stats["types"][row["type"]] = row["total"]
        stats["statuses"] = _user_rows(cursor, """
            SELECT status, COUNT(*) AS total
            FROM transactions
            WHERE user_id=%s
            GROUP BY status
            ORDER BY total DESC
            LIMIT 6
        """, (user_id,))
        stats["recent"] = _user_rows(cursor, """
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


def _clear_user_frame(frame):
    for child in frame.winfo_children():
        child.destroy()


def _user_stat_card(parent, title, value, note, row, column, bg="#f4dcff"):
    card = tk.Frame(parent, bg=bg, highlightbackground="#d8b9e4", highlightthickness=1)
    card.grid(row=row, column=column, padx=8, pady=8, sticky="nsew")
    tk.Label(card, text=title, bg=bg, fg=BORROW_TEXT, font=("Arial", 12, "bold"), anchor="w").pack(fill="x", padx=18, pady=(14, 2))
    tk.Label(card, text=str(value), bg=bg, fg="#09060a", font=("Arial", 25, "bold"), anchor="w").pack(fill="x", padx=18)
    tk.Label(card, text=note, bg=bg, fg=BORROW_MUTED, font=("Arial", 10), anchor="w").pack(fill="x", padx=18, pady=(2, 14))


def _user_draw_chart(canvas, values):
    canvas.delete("all")
    width = int(canvas["width"])
    height = int(canvas["height"])
    pad = 34
    labels = list(values.keys())
    counts = [int(values[label] or 0) for label in labels]
    max_count = max(counts + [1])
    colors = [BORROW_ACCENT, BORROW_PRIMARY]
    canvas.create_line(pad, height - pad, width - 20, height - pad, fill="#bda8c7")
    canvas.create_line(pad, 18, pad, height - pad, fill="#bda8c7")
    available_width = width - pad - 40
    bar_width = max(50, available_width // max(len(labels) * 2, 1))
    gap = (available_width - (bar_width * len(labels))) // max(len(labels), 1)
    for index, label in enumerate(labels):
        x1 = pad + gap // 2 + index * (bar_width + gap)
        bar_height = int((height - pad - 36) * (counts[index] / max_count))
        y1 = height - pad - bar_height
        x2 = x1 + bar_width
        canvas.create_rectangle(x1, y1, x2, height - pad, fill=colors[index], outline="")
        canvas.create_text((x1 + x2) // 2, y1 - 10, text=str(counts[index]), fill=BORROW_TEXT, font=("Arial", 10, "bold"))
        canvas.create_text((x1 + x2) // 2, height - 14, text=label.title(), fill=BORROW_TEXT, font=("Arial", 10))


def _user_status_list(parent, statuses):
    if not statuses:
        tk.Label(parent, text="No transactions yet", bg=BORROW_PANEL, fg=BORROW_MUTED, font=("Arial", 12)).pack(anchor="w", padx=18, pady=10)
        return
    max_total = max([row["total"] for row in statuses] + [1])
    for row in statuses:
        line = tk.Frame(parent, bg=BORROW_PANEL)
        line.pack(fill="x", padx=18, pady=6)
        label = str(row["status"]).replace("_", " ").title()
        tk.Label(line, text=label, bg=BORROW_PANEL, fg=BORROW_TEXT, font=("Arial", 11, "bold"), width=16, anchor="w").pack(side="left")
        bar_wrap = tk.Frame(line, bg="#ead7ef", height=12)
        bar_wrap.pack(side="left", fill="x", expand=True, padx=8)
        tk.Frame(bar_wrap, bg=BORROW_ACCENT, height=12).place(relx=0, rely=0, relheight=1, relwidth=max(row["total"] / max_total, 0.05))
        tk.Label(line, text=str(row["total"]), bg=BORROW_PANEL, fg=BORROW_TEXT, font=("Arial", 11, "bold"), width=4).pack(side="right")


def _show_user_overview(content_frame, user, force=True, refresh_token=None):
    if not content_frame.winfo_exists():
        return

    if refresh_token is None:
        refresh_token = object()
        content_frame._overview_refresh_token = refresh_token

    def schedule_next():
        if content_frame.winfo_exists() and getattr(content_frame, "_overview_refresh_token", None) is refresh_token:
            content_frame.after(5000, lambda: _show_user_overview(content_frame, user, force=False, refresh_token=refresh_token))

    stats = _user_stats(user["id"])
    snapshot = repr(stats)
    if not force and getattr(content_frame, "_overview_snapshot", None) == snapshot:
        schedule_next()
        return

    content_frame._overview_snapshot = snapshot
    _clear_user_frame(content_frame)

    header = tk.Frame(content_frame, bg=BORROW_BG)
    header.pack(fill="x", padx=20, pady=(18, 6))
    tk.Label(header, text="Dashboard Overview", bg=BORROW_BG, fg=BORROW_TEXT, font=("Arial", 24, "bold")).pack(side="left")

    summary = tk.Frame(content_frame, bg=BORROW_BG)
    summary.pack(fill="x", padx=12, pady=4)
    for col in range(4):
        summary.grid_columnconfigure(col, weight=1)
    _user_stat_card(summary, "Pending Requests", stats["pending"], "waiting for admin review", 0, 0, "#f7d8e8")
    _user_stat_card(summary, "Released Items", stats["released"], "available for return", 0, 1)
    _user_stat_card(summary, "Returned Items", stats["returned"], "completed returns", 0, 2)
    _user_stat_card(summary, "Cart Items", stats["cart"], "ready for request", 0, 3)

    middle = tk.Frame(content_frame, bg=BORROW_BG)
    middle.pack(fill="both", expand=True, padx=20, pady=8)
    middle.grid_columnconfigure(0, weight=2)
    middle.grid_columnconfigure(1, weight=1)
    middle.grid_columnconfigure(2, weight=1)
    middle.grid_rowconfigure(0, weight=1)

    chart_panel = tk.Frame(middle, bg=BORROW_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    chart_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
    tk.Label(chart_panel, text="Your Transaction Types", bg=BORROW_PANEL, fg=BORROW_TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(14, 4))
    chart = tk.Canvas(chart_panel, width=430, height=230, bg=BORROW_PANEL, highlightthickness=0)
    chart.pack(fill="both", expand=True, padx=12, pady=(0, 12))
    _user_draw_chart(chart, stats["types"])

    quick_panel = tk.Frame(middle, bg=BORROW_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    quick_panel.grid(row=0, column=1, sticky="nsew", padx=10)
    tk.Label(quick_panel, text="Quick Summary", bg=BORROW_PANEL, fg=BORROW_TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(14, 8))
    for label, value in (("Pending", stats["pending"]), ("Released", stats["released"]), ("Returned", stats["returned"]), ("Cart", stats["cart"])):
        row = tk.Frame(quick_panel, bg=BORROW_PANEL)
        row.pack(fill="x", padx=18, pady=8)
        tk.Label(row, text=label, bg=BORROW_PANEL, fg=BORROW_MUTED, font=("Arial", 11), anchor="w").pack(side="left")
        tk.Label(row, text=str(value), bg=BORROW_PANEL, fg=BORROW_TEXT, font=("Arial", 15, "bold"), anchor="e").pack(side="right")

    status_panel = tk.Frame(middle, bg=BORROW_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    status_panel.grid(row=0, column=2, sticky="nsew", padx=(10, 0))
    tk.Label(status_panel, text="Status Breakdown", bg=BORROW_PANEL, fg=BORROW_TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(14, 8))
    _user_status_list(status_panel, stats["statuses"])

    recent_panel = tk.Frame(content_frame, bg=BORROW_PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    recent_panel.pack(fill="x", padx=20, pady=(4, 20))
    tk.Label(recent_panel, text="Recent Activity", bg=BORROW_PANEL, fg=BORROW_TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(12, 4))
    if stats["recent"]:
        for row in stats["recent"]:
            text = f"{row.get('type', '').title()} {row.get('quantity') or 1} x {row.get('item_name') or 'Item'} ({row.get('status')})"
            tk.Label(recent_panel, text=text, bg=BORROW_PANEL, fg=BORROW_MUTED, font=("Arial", 11), anchor="w").pack(fill="x", padx=18, pady=3)
    else:
        tk.Label(recent_panel, text="No recent activity", bg=BORROW_PANEL, fg=BORROW_MUTED, font=("Arial", 11), anchor="w").pack(fill="x", padx=18, pady=(3, 12))
    schedule_next()


def open_user_dashboard(root, user):
    print(f"Loading user dashboard UI: {USER_DASHBOARD_UI_VERSION}")
    win = tk.Toplevel(root)
    win.title("User Dashboard")
    win.withdraw()
    win.configure(bg=BORROW_BG)

    shell = tk.Frame(win, bg=BORROW_BG)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg=BORROW_SIDEBAR, width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg=BORROW_SIDEBAR)
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg=BORROW_SIDEBAR, fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg=BORROW_SIDEBAR, fg=BORROW_ACCENT, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="User Portal", bg=BORROW_SIDEBAR, fg=BORROW_ACCENT, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(0, 18))

    content = tk.Frame(shell, bg=BORROW_BG)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=BORROW_BG, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text=f"Welcome, {user['name']} (User)", bg=BORROW_BG, fg=BORROW_TEXT, font=("Arial", 22, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Button(topbar, text=f"Notifications ({get_unread_count(user['id'])})", bg="#ffffff", fg=BORROW_TEXT, font=("Arial", 12, "bold"), relief="flat", padx=22, pady=10, command=lambda: open_notifications_window(win, user["id"])).pack(side="right", padx=24)

    main_area = tk.Frame(content, bg=BORROW_BG)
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
        "activeforeground": BORROW_ACCENT,
    }
    nav_buttons = []

    def add_nav(text, command, active=False):
        button = tk.Button(sidebar, text=text, bg="#d9c7ff" if active else BORROW_SIDEBAR, fg=BORROW_ACCENT if active else BORROW_TEXT, command=command, **btn_style)
        button.pack(fill="x", padx=20, pady=6)
        nav_buttons.append(button)
        return button

    def set_active(active_button):
        for button in nav_buttons:
            button.configure(bg=BORROW_SIDEBAR, fg=BORROW_TEXT)
        active_button.configure(bg="#d9c7ff", fg=BORROW_ACCENT)

    overview_button = add_nav("Overview", lambda: None, active=True)
    overview_button.configure(command=lambda: [set_active(overview_button), _show_user_overview(main_area, user)])
    add_nav("Borrow Items", lambda: open_borrow_items(win, user))
    add_nav("Return Items", lambda: open_return_items(win, user))
    add_nav("My Cart", lambda: open_cart_window(win, user))
    add_nav("History", lambda: open_history(win, user))

    footer = tk.Frame(sidebar, bg=BORROW_SIDEBAR)
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Logout", bg=BORROW_PRIMARY, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=lambda: logout_and_return(win, root)).pack(fill="x")

    _show_user_overview(main_area, user)
    win.bind("<Escape>", lambda e: win.destroy())
    win.update_idletasks()
    win.attributes("-fullscreen", True)
    win.deiconify()
    win.lift()
    win.focus_force()
