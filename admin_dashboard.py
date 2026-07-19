import os
import sys
import subprocess
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
from db import get_connection
import serial
from admin_requests import open_admin_transactions
from archived import open_archived_users
from admin_log import log_admin_action
from archived_items import open_archived_items
from tree_refresh import sync_treeview

def logout_and_return(win, root):
    win.destroy()
    if root and root.winfo_exists():
        root.deiconify()
        root.attributes("-fullscreen", True)
        root.lift()
        root.focus_force()
        return

    root.deiconify()    # ✅ show RFID window again
#Coder: Jeim Stoffel V. Laroza
# ---------------- ADMIN DASHBOARD ---------------- #
def open_admin_dashboard(root, admin):
    win = tk.Toplevel(root) 
    win.title("Admin Dashboard")
    win.attributes("-fullscreen", True)
    win.lift()
    win.focus_force()
    win.configure(bg="#ecf0f1")

    from archived import open_archived_users  # ✅ import the archive viewer

    tk.Label(win, text=f"Welcome, {admin['name']} (Admin)", font=("Arial", 28, "bold"), bg="#800000", fg="white", pady=20).pack(fill="x")

    frame = tk.Frame(win, bg="#ecf0f1")
    frame.pack(expand=True)

    btn_style = {"font": ("Arial", 22, "bold"), "width": 25, "height": 2, "relief": "flat", "bd": 0}

    # --- Buttons ---
    tk.Button(frame, text="👥 Manage Users", bg="#800000", fg="white", command=lambda: open_manage_users(win, admin), **btn_style).pack(pady=20)
    tk.Button(frame, text="📦 Manage Items", bg="#800000", fg="white", command=lambda: open_manage_items(win, admin), **btn_style).pack(pady=20)
    tk.Button(frame, text="📊 Transactions", bg="#800000", fg="white", command=lambda: open_admin_transactions(win, admin), **btn_style).pack(pady=20)
    # ✅ NEW: Archived Users Button
    tk.Button(frame, text="📁 Archives", bg="#800000",  fg="white", command=lambda: open_archived_users(win), **btn_style).pack(pady=20)

    tk.Button(frame, text="🚪 Logout", bg="#800000", fg="white", command=lambda: logout_and_return(win, root),  **btn_style).pack(pady=40)

    win.bind("<Escape>", lambda e: win.destroy())


# ---------------- MANAGE USERS ---------------- #
def open_manage_users(win, admin):
    users_win = tk.Toplevel(win)
    users_win.title("Manage Users")
    users_win.attributes("-fullscreen", True)
    users_win.configure(bg=BG)

    shell = tk.Frame(users_win, bg=BG)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg="#fff1fb", width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg="#fff1fb")
    brand.pack(fill="x", pady=(28, 24), padx=22)
    tk.Label(brand, text="INVENTORY", bg="#fff1fb", fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg="#fff1fb", fg=ACCENT, font=("Arial", 22, "bold")).pack(side="right")

    tk.Label(sidebar, text="User Management", bg="#fff1fb", fg=ACCENT, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(8, 18))

    content = tk.Frame(shell, bg=BG)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=BG, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text="User Management", bg=BG, fg=TEXT, font=("Arial", 24, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text=f"{admin['name']} (Admin)", bg="#ffffff", fg=TEXT, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    toolbar = tk.Frame(content, bg=BG)
    toolbar.pack(fill="x", padx=24, pady=(0, 10))
    search_box = tk.Frame(toolbar, bg="#ffffff", highlightbackground="#d8b9e4", highlightthickness=1)
    search_box.pack(side="left", fill="x", expand=True)
    tk.Label(search_box, text="Search", bg="#ffffff", fg=MUTED, font=("Arial", 12, "bold")).pack(side="left", padx=(14, 8), pady=10)
    search_entry = tk.Entry(search_box, font=("Arial", 13), relief="flat", bg="#ffffff", fg=TEXT)
    search_entry.pack(side="left", fill="x", expand=True, padx=(0, 14), pady=10)

    frame = tk.Frame(content, bg=PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    frame.pack(fill="both", expand=True, padx=24, pady=(0, 24))
    cols = ("id", "name", "rfid_code", "role", "section")
    style = ttk.Style(users_win)
    style.theme_use("default")
    style.configure("Users.Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=TEXT, rowheight=34, font=("Arial", 11), borderwidth=0)
    style.configure("Users.Treeview.Heading", background="#f4dcff", foreground=TEXT, font=("Arial", 11, "bold"), relief="flat")
    style.map("Users.Treeview", background=[("selected", "#d9c7ff")], foreground=[("selected", TEXT)])
    tree = ttk.Treeview(frame, columns=cols, show="headings", height=20, style="Users.Treeview")
    for col in cols:
        tree.heading(col, text=col.replace("_", " ").title())
        tree.column(col, width=200, anchor="center")
    tree.pack(fill="both", expand=True, side="left", padx=14, pady=14)
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y", pady=14)

    def load_users(filter_text=None):
        conn = get_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.", parent=users_win); return
        cursor = conn.cursor(dictionary=True)
        if filter_text:
            q = """SELECT id, name, rfid_code, role, section FROM users WHERE role IN ('user','faculty') AND (name LIKE %s OR rfid_code LIKE %s OR role LIKE %s OR section LIKE %s)"""
            like = f"%{filter_text}%"
            cursor.execute(q, (like, like, like, like))
        else:
            cursor.execute("SELECT id, name, rfid_code, role, section FROM users WHERE role IN ('user','faculty')")
        users = cursor.fetchall(); cursor.close(); conn.close()
        rows = [(u["id"], u["name"], u["rfid_code"], u["role"], u["section"] if u["section"] else "") for u in users]
        sync_treeview(tree, rows, key_index=0)

    load_users()
    def on_type(event): load_users(search_entry.get().strip() or None)
    search_entry.bind("<KeyRelease>", on_type)

    sidebar_btn_style = {
        "font": ("Arial", 15, "bold"),
        "width": 20,
        "height": 2,
        "relief": "flat",
        "bd": 0,
        "anchor": "w",
        "padx": 24,
        "activebackground": "#ead7ef",
        "activeforeground": ACCENT,
    }
    tk.Button(sidebar, text="Register User", bg="#fff1fb", fg=TEXT, command=lambda: open_register_window(users_win, load_users), **sidebar_btn_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Update User", bg="#fff1fb", fg=TEXT, command=lambda: open_update_window(users_win, tree, load_users), **sidebar_btn_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Add to Archive", bg="#fff1fb", fg=TEXT, command=lambda: archive_user(tree, load_users, users_win), **sidebar_btn_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Refresh", bg="#fff1fb", fg=TEXT, command=lambda: load_users(search_entry.get().strip()), **sidebar_btn_style).pack(fill="x", padx=20, pady=6)

    footer = tk.Frame(sidebar, bg="#fff1fb")
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Back to Dashboard", bg=PRIMARY, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=users_win.destroy).pack(fill="x")
    users_win.bind("<Escape>", lambda e: users_win.destroy())


def open_register_window(parent, refresh_callback):
    reg_win = tk.Toplevel(parent)
    reg_win.title("Register New User")
    reg_win.geometry("520x500")
    reg_win.configure(bg=BG)
    reg_win.transient(parent)
    reg_win.grab_set()

    panel = tk.Frame(reg_win, bg=PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    panel.pack(fill="both", expand=True, padx=28, pady=28)

    tk.Label(panel, text="Register New User", font=("Arial", 22, "bold"), bg=PANEL, fg=TEXT).pack(anchor="w", padx=28, pady=(24, 4))
    tk.Label(panel, text="Create a new user or faculty RFID account.", font=("Arial", 11), bg=PANEL, fg=MUTED).pack(anchor="w", padx=28, pady=(0, 22))

    frame = tk.Frame(panel, bg=PANEL)
    frame.pack(fill="x", padx=28)
    frame.grid_columnconfigure(1, weight=1)

    label_style = {"bg": PANEL, "fg": TEXT, "font": ("Arial", 11, "bold"), "anchor": "w"}
    entry_style = {"font": ("Arial", 13), "relief": "flat", "bg": "#ffffff", "fg": TEXT, "highlightbackground": "#d8b9e4", "highlightthickness": 1}

    tk.Label(frame, text="Name", **label_style).grid(row=0, column=0, sticky="w", padx=(0, 14), pady=9)
    name_entry = tk.Entry(frame, **entry_style)
    name_entry.grid(row=0, column=1, sticky="ew", pady=9, ipady=8)
    tk.Label(frame, text="RFID Code", **label_style).grid(row=1, column=0, sticky="w", padx=(0, 14), pady=9)
    rfid_entry = tk.Entry(frame, **entry_style)
    rfid_entry.grid(row=1, column=1, sticky="ew", pady=9, ipady=8)
    tk.Label(frame, text="Role", **label_style).grid(row=2, column=0, sticky="w", padx=(0, 14), pady=9)
    role_var = tk.StringVar(value="user")
    role_menu = tk.OptionMenu(frame, role_var, "user", "faculty")
    role_menu.configure(bg="#ffffff", fg=TEXT, activebackground="#ead7ef", activeforeground=TEXT, relief="flat", highlightbackground="#d8b9e4", font=("Arial", 12), width=18)
    role_menu.grid(row=2, column=1, sticky="w", pady=9, ipady=4)
    tk.Label(frame, text="Section", **label_style).grid(row=3, column=0, sticky="w", padx=(0, 14), pady=9)
    section_entry = tk.Entry(frame, **entry_style)
    section_entry.grid(row=3, column=1, sticky="ew", pady=9, ipady=8)

    def register_user():
        name = name_entry.get().strip(); rfid = rfid_entry.get().strip(); role = role_var.get(); section = section_entry.get().strip()
        
        if not name or not rfid:
            messagebox.showerror("Error", "Name and RFID Code are required.", parent=reg_win); return
        conn = get_connection()
        
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.", parent=reg_win); return
        cursor = conn.cursor()
        
        try:
            cursor.execute("INSERT INTO users (name, rfid_code, password, role, section) VALUES (%s, %s, '', %s, %s)", (name, rfid, role, section if section else None))
            conn.commit(); messagebox.showinfo("Success", f"User {name} ({role}) registered successfully.", parent=reg_win); refresh_callback(); reg_win.destroy()
            log_admin_action(
                admin_name="Admin",
                action=f"Registered new user '{name}' ({role})",
                item_name=None,             # Not an item — leave as None
                user_name=name              # The user being created
            )


        except Exception as e:
            messagebox.showerror("Error", f"Failed to register user: {e}", parent=reg_win)
        
        finally:
            cursor.close(); conn.close()
    actions = tk.Frame(panel, bg=PANEL)
    actions.pack(fill="x", padx=28, pady=(28, 0))
    tk.Button(actions, text="Cancel", bg="#ffffff", fg=TEXT, font=("Arial", 12, "bold"), relief="flat", padx=24, pady=10, command=reg_win.destroy).pack(side="left")
    tk.Button(actions, text="Register", bg=PRIMARY, fg="white", font=("Arial", 12, "bold"), relief="flat", padx=32, pady=10, command=register_user).pack(side="right")
    name_entry.focus_set()
    reg_win.bind("<Escape>", lambda e: reg_win.destroy())


def open_update_window(parent, tree, refresh_callback):
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Please select a user to update.", parent=parent); return
    values = tree.item(selected[0])["values"]; user_id, name, rfid_code, role, section = values
    upd_win = tk.Toplevel(parent)
    upd_win.title("Update User")
    upd_win.geometry("520x500")
    upd_win.configure(bg=BG)
    upd_win.transient(parent)
    upd_win.grab_set()

    panel = tk.Frame(upd_win, bg=PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    panel.pack(fill="both", expand=True, padx=28, pady=28)

    tk.Label(panel, text="Update User", font=("Arial", 22, "bold"), bg=PANEL, fg=TEXT).pack(anchor="w", padx=28, pady=(24, 4))
    tk.Label(panel, text=f"Editing account ID {user_id}.", font=("Arial", 11), bg=PANEL, fg=MUTED).pack(anchor="w", padx=28, pady=(0, 22))

    frame = tk.Frame(panel, bg=PANEL)
    frame.pack(fill="x", padx=28)
    frame.grid_columnconfigure(1, weight=1)

    label_style = {"bg": PANEL, "fg": TEXT, "font": ("Arial", 11, "bold"), "anchor": "w"}
    entry_style = {"font": ("Arial", 13), "relief": "flat", "bg": "#ffffff", "fg": TEXT, "highlightbackground": "#d8b9e4", "highlightthickness": 1}

    tk.Label(frame, text="Name", **label_style).grid(row=0, column=0, sticky="w", padx=(0, 14), pady=9)
    name_entry = tk.Entry(frame, **entry_style)
    name_entry.insert(0, name)
    name_entry.grid(row=0, column=1, sticky="ew", pady=9, ipady=8)
    tk.Label(frame, text="RFID Code", **label_style).grid(row=1, column=0, sticky="w", padx=(0, 14), pady=9)
    rfid_entry = tk.Entry(frame, **entry_style)
    rfid_entry.insert(0, rfid_code)
    rfid_entry.grid(row=1, column=1, sticky="ew", pady=9, ipady=8)
    tk.Label(frame, text="Role", **label_style).grid(row=2, column=0, sticky="w", padx=(0, 14), pady=9)
    role_var = tk.StringVar(value=role)
    role_menu = tk.OptionMenu(frame, role_var, "user", "faculty")
    role_menu.configure(bg="#ffffff", fg=TEXT, activebackground="#ead7ef", activeforeground=TEXT, relief="flat", highlightbackground="#d8b9e4", font=("Arial", 12), width=18)
    role_menu.grid(row=2, column=1, sticky="w", pady=9, ipady=4)
    tk.Label(frame, text="Section", **label_style).grid(row=3, column=0, sticky="w", padx=(0, 14), pady=9)
    section_entry = tk.Entry(frame, **entry_style)
    section_entry.insert(0, section if section else "")
    section_entry.grid(row=3, column=1, sticky="ew", pady=9, ipady=8)

    def update_user():
        new_name = name_entry.get().strip(); new_rfid = rfid_entry.get().strip(); new_role = role_var.get(); new_section = section_entry.get().strip()
        
        if not new_name or not new_rfid:
            messagebox.showerror("Error", "Name and RFID Code are required.", parent=upd_win); return
        conn = get_connection()
       
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.", parent=upd_win); return
        cursor = conn.cursor()
        
        try:
            cursor.execute("UPDATE users SET name=%s, rfid_code=%s, role=%s, section=%s WHERE id=%s", (new_name, new_rfid, new_role, new_section if new_section else None, user_id))
            conn.commit(); messagebox.showinfo("Success", "User updated successfully.", parent=upd_win); refresh_callback(); upd_win.destroy()
            log_admin_action(
                admin_name="Admin",
                action=f"Updated user '{new_name}' ({new_role}) information",
                item_name=None,
                user_name=new_name
            )


        except Exception as e:
            messagebox.showerror("Error", f"Failed to update user: {e}", parent=upd_win)
       
        finally:
            cursor.close(); conn.close()
    actions = tk.Frame(panel, bg=PANEL)
    actions.pack(fill="x", padx=28, pady=(28, 0))
    tk.Button(actions, text="Cancel", bg="#ffffff", fg=TEXT, font=("Arial", 12, "bold"), relief="flat", padx=24, pady=10, command=upd_win.destroy).pack(side="left")
    tk.Button(actions, text="Save Changes", bg=PRIMARY, fg="white", font=("Arial", 12, "bold"), relief="flat", padx=32, pady=10, command=update_user).pack(side="right")
    name_entry.focus_set()
    upd_win.bind("<Escape>", lambda e: upd_win.destroy())


def archive_user(tree, refresh_callback, parent_win=None):
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Please select a user to archive.", parent=parent_win)
        return

    user_id, name, rfid_code, role, section = tree.item(selected[0])["values"]

    confirm = messagebox.askyesno("Confirm Archive",
                                  f"Are you sure you want to move '{name}' ({role}) to the archive?",
                                  parent=parent_win)
    if not confirm:
        return

    conn = get_connection()
    if not conn:
        messagebox.showerror("DB Error", "Cannot connect to database.", parent=parent_win)
        return

    cursor = conn.cursor()
    try:
        # Move user to archived_users table
        cursor.execute("""
            INSERT INTO archived_users (name, rfid_code, role, section, archived_at)
            SELECT name, rfid_code, role, section, NOW()
            FROM users WHERE id=%s
        """, (user_id,))
        # Remove from main table
        cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
        conn.commit()
        messagebox.showinfo("Archived", f"'{name}' has been moved to archive successfully.", parent=parent_win)
        log_admin_action(
            admin_name="Admin",
            action=f"Archived user '{name}' ({role})",
            item_name=None,
            user_name=name
        )


        refresh_callback()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to archive user: {e}", parent=parent_win)
    finally:
        cursor.close()
        conn.close()



# ---------------- MANAGE ITEMS ---------------- #
def open_manage_items(root, admin=None):
    items_win = tk.Toplevel(root)
    items_win.title("Manage Items (Grouped View)")
    items_win.attributes("-fullscreen", True)
    items_win.configure(bg=BG)

    shell = tk.Frame(items_win, bg=BG)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg="#fff1fb", width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg="#fff1fb")
    brand.pack(fill="x", pady=(28, 24), padx=22)
    tk.Label(brand, text="INVENTORY", bg="#fff1fb", fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg="#fff1fb", fg=ACCENT, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="Item Management", bg="#fff1fb", fg=ACCENT, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(8, 18))

    content = tk.Frame(shell, bg=BG)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=BG, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text="Item Management", bg=BG, fg=TEXT, font=("Arial", 24, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="Grouped View", bg="#ffffff", fg=TEXT, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    summary = tk.Frame(content, bg=BG)
    summary.pack(fill="x", padx=24, pady=(0, 10))
    tk.Label(summary, text="Grouped inventory records with stock, reservation, availability, and image status.", bg=BG, fg=MUTED, font=("Arial", 12), anchor="w").pack(side="left")

    frame = tk.Frame(content, bg=PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    frame.pack(fill="both", expand=True, padx=24, pady=(0, 24))

    # Treeview columns
    cols = ("item_name", "category", "stock", "reserved_count", "available", "status", "image")
    style = ttk.Style(items_win)
    style.theme_use("default")
    style.configure("Items.Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=TEXT, rowheight=34, font=("Arial", 11), borderwidth=0)
    style.configure("Items.Treeview.Heading", background="#f4dcff", foreground=TEXT, font=("Arial", 11, "bold"), relief="flat")
    style.map("Items.Treeview", background=[("selected", "#d9c7ff")], foreground=[("selected", TEXT)])
    tree = ttk.Treeview(frame, columns=cols, show="headings", height=20, style="Items.Treeview")
    # --- Right Click Menu ---
    menu = tk.Menu(tree, tearoff=0)
    menu.add_command(label="🗃 Archive Item", command=lambda: archive_selected_item(tree))

    def show_context_menu(event):
        try:
            tree.selection_set(tree.identify_row(event.y))
            menu.post(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    tree.bind("<Button-3>", show_context_menu)

    for col in cols:
        tree.heading(col, text=col.replace("_", " ").title())
        tree.column(col, width=160, anchor="center")

    tree.pack(fill="both", expand=True, side="left", padx=14, pady=14)

    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y", pady=14)

    # --- Function to load grouped items ---
    def load_items():
        conn = get_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.", parent=items_win)
            return

        cursor = conn.cursor(dictionary=True)

        # 🧾 GROUPED VIEW QUERY
        cursor.execute("""
            SELECT 
                name,
                category,
                COUNT(*) AS total_items,
                SUM(GREATEST(stock, 0)) AS stock,
                SUM(GREATEST(reserved_count, 0)) AS reserved_count,
                SUM(GREATEST(stock - reserved_count, 0)) AS available,
                MIN(image_path) AS image_path
            FROM items
            GROUP BY name, category
            ORDER BY name ASC;
        """)


        items = cursor.fetchall()
        cursor.close()
        conn.close()

        rows = []
        item_ids = []
        for i in items:
            img_status = "🖼️ Yes" if i.get("image_path") else "❌ None"

            stock = i["stock"] or 0
            reserved = i["reserved_count"] or 0
            available = i["available"] or 0

            # ✅ Label logic for status
            if stock == 0:
                status = "unavailable"
            elif reserved >= stock:
                status = "reserved"
            elif 0 < reserved < stock:
                status = "partially_reserved"
            else:
                status = "available"

            item_ids.append(f"{i['name']}|{i['category']}")
            rows.append((
                i["name"],
                i["category"],
                stock,
                reserved,
                available,
                status,
                img_status
            ))
        sync_treeview(tree, rows, item_ids=item_ids)

    # --- Auto-refresh (every 2 seconds) ---
    def auto_refresh_items():
        load_items()
        items_win.after(5000, auto_refresh_items)

    # Initial load
    load_items()
    auto_refresh_items()


    sidebar_btn_style = {
        "font": ("Arial", 15, "bold"),
        "width": 20,
        "height": 2,
        "relief": "flat",
        "bd": 0,
        "anchor": "w",
        "padx": 24,
        "activebackground": "#ead7ef",
        "activeforeground": ACCENT,
    }
    tk.Button(sidebar, text="Add Item", bg="#fff1fb", fg=TEXT, command=lambda: open_add_item_window(items_win, load_items), **sidebar_btn_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Update Item", bg="#fff1fb", fg=TEXT, command=lambda: open_update_item_window(items_win, tree, load_items), **sidebar_btn_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Delete Item", bg="#fff1fb", fg=TEXT, command=lambda: delete_item(tree, load_items, items_win), **sidebar_btn_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Refresh", bg="#fff1fb", fg=TEXT, command=load_items, **sidebar_btn_style).pack(fill="x", padx=20, pady=6)

    footer = tk.Frame(sidebar, bg="#fff1fb")
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Back to Dashboard", bg=PRIMARY, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=items_win.destroy).pack(fill="x")

    items_win.bind("<Escape>", lambda e: items_win.destroy())

# ---------------- ADD ITEM w/ RFID scanning on COM3 ---------------- #
def open_add_item_window(parent, refresh_callback):
    import time, threading, os, shutil
    from tkinter import ttk, filedialog, messagebox

    add_win = tk.Toplevel(parent)
    add_win.title("Add New Item (RFID Scan)")
    add_win.geometry("620x560")
    add_win.configure(bg=BG)
    add_win.resizable(False, False)
    add_win.transient(parent)
    add_win.grab_set()

    panel = tk.Frame(add_win, bg=PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    panel.pack(fill="both", expand=True, padx=28, pady=28)

    tk.Label(panel, text="Add New Item", font=("Arial", 22, "bold"), bg=PANEL, fg=TEXT).pack(anchor="w", padx=28, pady=(24, 4))
    tk.Label(panel, text="Enter item details, then scan RFID tags to save inventory records.", font=("Arial", 11), bg=PANEL, fg=MUTED).pack(anchor="w", padx=28, pady=(0, 22))

    form_frame = tk.Frame(panel, bg=PANEL)
    form_frame.pack(fill="x", padx=28)
    form_frame.grid_columnconfigure(1, weight=1)

    label_style = {"font": ("Arial", 11, "bold"), "bg": PANEL, "fg": TEXT, "anchor": "w"}
    entry_style = {"font": ("Arial", 13), "relief": "flat", "bg": "#ffffff", "fg": TEXT, "highlightbackground": "#d8b9e4", "highlightthickness": 1}

    tk.Label(form_frame, text="Item Name", **label_style).grid(row=0, column=0, sticky="w", pady=9, padx=(0, 14))
    name_entry = tk.Entry(form_frame, **entry_style)
    name_entry.grid(row=0, column=1, columnspan=2, sticky="ew", pady=9, ipady=8)

    tk.Label(form_frame, text="Category", **label_style).grid(row=1, column=0, sticky="w", pady=9, padx=(0, 14))
    category_box = ttk.Combobox(form_frame, values=["Electronics", "Networking", "Tools", "Consumables"], font=("Arial", 12), state="readonly")
    category_box.grid(row=1, column=1, columnspan=2, sticky="ew", pady=9, ipady=6)

    tk.Label(form_frame, text="Quantity", **label_style).grid(row=2, column=0, sticky="w", pady=9, padx=(0, 14))
    quantity_entry = tk.Entry(form_frame, **entry_style)
    quantity_entry.grid(row=2, column=1, columnspan=2, sticky="ew", pady=9, ipady=8)

    tk.Label(form_frame, text="Image", **label_style).grid(row=3, column=0, sticky="w", pady=9, padx=(0, 14))
    image_path_var = tk.StringVar()
    image_entry = tk.Entry(form_frame, textvariable=image_path_var, **entry_style)
    image_entry.grid(row=3, column=1, sticky="ew", pady=9, ipady=8)
    def browse_image():
        path = filedialog.askopenfilename(
            title="Select Item Image",
            filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.gif")]
        )
        if path:
            images_dir = "images"
            os.makedirs(images_dir, exist_ok=True)
            filename = os.path.basename(path)
            dest = os.path.join(images_dir, filename)
            try:
                shutil.copy(path, dest)
                image_path_var.set(filename)
                messagebox.showinfo("Image Added", f"'{filename}' uploaded successfully!", parent=add_win)
            except Exception as e:
                messagebox.showerror("Error", f"Could not copy image:\n{e}", parent=add_win)

    browse_btn = tk.Button(form_frame, text="Browse", font=("Arial", 11, "bold"),
                           bg="#ffffff", fg=TEXT, activebackground="#ead7ef",
                           relief="flat", padx=18, cursor="hand2", command=browse_image)
    browse_btn.grid(row=3, column=2, padx=(10, 0), pady=9, ipady=7)
    # ===========================
    # Start HID Scan Logic
    # ===========================
    def start_hid_scan():
        name = name_entry.get().strip()
        category = category_box.get().strip()
        qty = quantity_entry.get().strip()
        image_file = image_path_var.get().strip() or None

        if not name or not category or not qty.isdigit() or int(qty) <= 0:
            messagebox.showerror("Error", "Please provide valid Name, Category, and positive Quantity.", parent=add_win)
            return

        qty = int(qty)
        scanned = []

        def tag_exists(tag, popup):
            conn = get_connection()
            if not conn:
                messagebox.showerror("DB Error", "Cannot connect to database.", parent=popup)
                return True
            cur = conn.cursor()
            try:
                cur.execute("SELECT COUNT(*) FROM items WHERE rfid_code=%s", (tag,))
                return (cur.fetchone()[0] or 0) > 0
            finally:
                cur.close()
                conn.close()

        # ✅ If category is consumable → only one RFID scan
        if category.lower() == "consumables":
            scan_popup = tk.Toplevel(add_win)
            scan_popup.title("Scan RFID tag (Consumable)")
            scan_popup.attributes("-topmost", True)
            scan_popup.geometry("500x340")
            scan_popup.configure(bg="#ecf0f1")

            tk.Label(scan_popup, text=f"Scanning 1 RFID for '{name}' (Consumable)", font=("Arial", 16, "bold"), bg="#ecf0f1").pack(pady=10)
            info_label = tk.Label(scan_popup, text="Scan or manually type one RFID code, then press Enter.", font=("Arial", 14), bg="#ecf0f1", fg="#2c3e50")
            info_label.pack(pady=8)

            entry = tk.Entry(scan_popup, font=("Arial", 14), width=34)
            entry.pack(pady=(6, 10), ipady=6)
            entry.focus_set()
            scan_popup.after(100, entry.focus_force)

            def submit_tag():
                tag = entry.get().strip()
                entry.delete(0, tk.END)
                if not tag:
                    messagebox.showwarning("Warning", "No RFID detected!", parent=scan_popup)
                    entry.focus_force()
                    return
                if tag_exists(tag, scan_popup):
                    info_label.config(text=f"RFID already exists in inventory ({tag})")
                    entry.focus_force()
                    return

                scanned.append(tag)
                entry.config(state="disabled")
                add_tag_btn.config(state="disabled")
                info_label.config(text="RFID received. Saving to database...")
                save_to_db()

            def on_key(event):
                if event.keysym == "Return":
                    submit_tag()

            def save_to_db():
                conn = get_connection()
                if not conn:
                    messagebox.showerror("DB Error", "Cannot connect to database.", parent=scan_popup)
                    return
                cur = conn.cursor()
                try:
                    # ✅ Single record, stock = qty
                    cur.execute(
                        """INSERT INTO items (name, category, stock, status, image_path, rfid_code)
                           VALUES (%s, %s, %s, 'available', %s, %s)""",
                        (name, category, qty, image_file, scanned[0])
                    )
                    conn.commit()
                    # ✅ Log to admin logs
                    log_admin_action(
                        admin_name="Admin",
                        action=f"Added new consumable item '{name}' ({qty} pcs)",
                        item_name=name)
                    messagebox.showinfo("Success", f"Added consumable item '{name}' ({qty} pcs)", parent=scan_popup)

                    refresh_callback()
                    scan_popup.destroy()
                    add_win.destroy()
                except Exception as e:
                    conn.rollback()
                    messagebox.showerror("DB Error", str(e), parent=scan_popup)
                finally:
                    cur.close()
                    conn.close()

            entry.bind("<Return>", on_key)
            add_tag_btn = tk.Button(scan_popup, text="Add RFID Code", bg="#27ae60", fg="white",
                                    font=("Arial", 12, "bold"), relief="flat", padx=18, pady=8,
                                    command=submit_tag)
            add_tag_btn.pack(pady=(0, 10))

        else:
            # 🧾 Non-consumable: Scan one RFID per item (with progress counter)
            scan_popup = tk.Toplevel(add_win)
            scan_popup.title("Scan RFID tags")
            scan_popup.attributes("-topmost", True)
            scan_popup.geometry("600x510")
            scan_popup.configure(bg="#ecf0f1")

            tk.Label(scan_popup, text=f"Scanning {qty} tag(s) for '{name}'", font=("Arial", 16, "bold"), bg="#ecf0f1").pack(pady=10)
            info_label = tk.Label(scan_popup, text="Scan or manually type each RFID code, then press Enter.", font=("Arial", 14), bg="#ecf0f1", fg="#2c3e50")
            info_label.pack(pady=8)

            # ✅ Progress counter label
            progress_label = tk.Label(scan_popup, text=f"Progress: 0 / {qty}", font=("Arial", 14, "bold"), bg="#ecf0f1", fg="#27ae60")
            progress_label.pack(pady=5)

            listbox = tk.Listbox(scan_popup, font=("Arial", 12), width=60, height=10)
            listbox.pack(pady=10, padx=10)

            entry = tk.Entry(scan_popup, font=("Arial", 14), width=36)
            entry.pack(pady=(0, 10), ipady=6)
            entry.focus_set()

            def on_key(event):
                if event.keysym == "Return":
                    tag = entry.get().strip()
                    entry.delete(0, tk.END)

                    if not tag:
                        info_label.config(text="Empty scan ignored.")
                        entry.focus_force()
                        return

                    if tag in scanned:
                        info_label.config(text=f"Duplicate tag ignored ({tag})")
                        entry.focus_force()
                        return

                    if tag_exists(tag, scan_popup):
                        info_label.config(text=f"RFID already exists in inventory ({tag})")
                        entry.focus_force()
                        return

                    # ✅ Valid new tag
                    scanned.append(tag)
                    listbox.insert("end", f"{len(scanned)}. {tag}")
                    progress_label.config(text=f"Progress: {len(scanned)} / {qty}")
                    info_label.config(text=f"Scanned {len(scanned)} of {qty} tags...")

                    # ✅ Stop scanning once we reach the required quantity
                    if len(scanned) >= qty:
                        entry.unbind("<Return>")           # Stop listening for more scans
                        entry.config(state="disabled")     # Disable entry field
                        info_label.config(text="Scan complete! Saving to database...")
                        progress_label.config(fg="#2980b9")
                        scan_popup.update()                # Refresh UI
                        save_to_db()                       # Save to DB
                        return  # Important: stop here

                    entry.focus_force()

            def save_to_db():
                conn = get_connection()
                if not conn:
                    messagebox.showerror("DB Error", "Cannot connect to database.", parent=scan_popup)
                    return

                cur = conn.cursor()
                try:
                    for tag in scanned:
                        cur.execute(
                            """INSERT INTO items (name, category, stock, status, image_path, rfid_code)
                            VALUES (%s, %s, %s, 'available', %s, %s)""",
                            (name, category, 1, image_file, tag)
                        )
                    conn.commit()
                    # ✅ Log to admin logs
                    log_admin_action(
                        admin_name="Admin",
                        action=f"Added {qty} new '{name}' item(s) ({category})",
                        item_name=name
                    )
                    messagebox.showinfo("Success", f"{qty} item(s) added successfully!", parent=scan_popup)
                    
                    refresh_callback()

                    # ✅ Close windows after successful save
                    scan_popup.after(800, scan_popup.destroy)
                    add_win.after(800, add_win.destroy)

                except Exception as e:
                    messagebox.showerror("DB Error", str(e), parent=scan_popup)
                finally:
                    cur.close()
                    conn.close()

            entry.bind("<Return>", on_key)
            tk.Button(scan_popup, text="Add RFID Code", bg="#27ae60", fg="white",
                      font=("Arial", 12, "bold"), relief="flat", padx=18, pady=8,
                      command=lambda: on_key(type("Event", (), {"keysym": "Return"})())).pack(pady=(0, 10))


    actions = tk.Frame(panel, bg=PANEL)
    actions.pack(fill="x", padx=28, pady=(34, 0))
    tk.Button(actions, text="Cancel", bg="#ffffff", fg=TEXT, font=("Arial", 12, "bold"), relief="flat", padx=24, pady=10, command=add_win.destroy).pack(side="left")
    tk.Button(actions, text="Start RFID Scan", bg=PRIMARY, fg="white", font=("Arial", 12, "bold"), relief="flat", padx=32, pady=10, command=start_hid_scan).pack(side="right")
    name_entry.focus_set()
    add_win.bind("<Escape>", lambda e: add_win.destroy())

def open_update_item_window(parent, tree, refresh_callback):
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Please select an item to update.", parent=parent); return
    values = tree.item(selected[0])["values"]
    original_name, original_category = values[0], values[1]
    name, category, quantity, status = values[0], values[1], values[2], values[5]
    upd_win = tk.Toplevel(parent)
    upd_win.title("Update Item")
    upd_win.geometry("620x560")
    upd_win.configure(bg=BG)
    upd_win.resizable(False, False)
    upd_win.transient(parent)
    upd_win.grab_set()

    panel = tk.Frame(upd_win, bg=PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    panel.pack(fill="both", expand=True, padx=28, pady=28)

    tk.Label(panel, text="Update Item", font=("Arial", 22, "bold"), bg=PANEL, fg=TEXT).pack(anchor="w", padx=28, pady=(24, 4))
    tk.Label(panel, text="Edit the selected grouped inventory record.", font=("Arial", 11), bg=PANEL, fg=MUTED).pack(anchor="w", padx=28, pady=(0, 22))

    frame = tk.Frame(panel, bg=PANEL)
    frame.pack(fill="x", padx=28)
    frame.grid_columnconfigure(1, weight=1)

    label_style = {"font": ("Arial", 11, "bold"), "bg": PANEL, "fg": TEXT, "anchor": "w"}
    entry_style = {"font": ("Arial", 13), "relief": "flat", "bg": "#ffffff", "fg": TEXT, "highlightbackground": "#d8b9e4", "highlightthickness": 1}

    tk.Label(frame, text="Name", **label_style).grid(row=0, column=0, sticky="w", padx=(0, 14), pady=9)
    name_entry = tk.Entry(frame, **entry_style)
    name_entry.insert(0, name)
    name_entry.grid(row=0, column=1, columnspan=2, sticky="ew", pady=9, ipady=8)
    tk.Label(frame, text="Category", **label_style).grid(row=1, column=0, sticky="w", padx=(0, 14), pady=9)
    category_box = ttk.Combobox(frame, values=["Electronics", "Networking", "Consumables", "Tools"], font=("Arial", 12), state="readonly")
    category_box.set(category)
    category_box.grid(row=1, column=1, columnspan=2, sticky="ew", pady=9, ipady=6)
    tk.Label(frame, text="Quantity", **label_style).grid(row=2, column=0, sticky="w", padx=(0, 14), pady=9)
    quantity_entry = tk.Entry(frame, **entry_style)
    quantity_entry.insert(0, quantity)
    quantity_entry.grid(row=2, column=1, columnspan=2, sticky="ew", pady=9, ipady=8)
    tk.Label(frame, text="Status", **label_style).grid(row=3, column=0, sticky="w", padx=(0, 14), pady=9)
    status_var = tk.StringVar(value=status)
    status_menu = tk.OptionMenu(frame, status_var, "available", "unavailable", "reserved", "partially_reserved", "borrowed")
    status_menu.configure(bg="#ffffff", fg=TEXT, activebackground="#ead7ef", activeforeground=TEXT, relief="flat", highlightbackground="#d8b9e4", font=("Arial", 12), width=18)
    status_menu.grid(row=3, column=1, sticky="w", pady=9, ipady=4)
    image_path_var = tk.StringVar(value="")
    image_label = tk.Entry(frame, textvariable=image_path_var, **entry_style)
    image_label.grid(row=4, column=1, sticky="ew", pady=9, ipady=8)
    tk.Label(frame, text="Image", **label_style).grid(row=4, column=0, sticky="w", padx=(0, 14), pady=9)

    def browse_image():
        path = filedialog.askopenfilename(title="Select New Image", filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.gif")])
        if path:
            images_dir = "images"; os.makedirs(images_dir, exist_ok=True)
            filename = os.path.basename(path); dest = os.path.join(images_dir, filename); shutil.copy(path, dest)
            image_path_var.set(filename); messagebox.showinfo("Success", f"Image '{filename}' uploaded successfully!", parent=upd_win)
    tk.Button(frame, text="Browse", bg="#ffffff", fg=TEXT, font=("Arial", 11, "bold"), relief="flat", padx=18, activebackground="#ead7ef", command=browse_image).grid(row=4, column=2, padx=(10, 0), pady=9, ipady=7)

    def update_item():
        new_name = name_entry.get().strip(); new_category = category_box.get().strip(); new_quantity = quantity_entry.get().strip(); new_status = status_var.get(); new_image = image_path_var.get().strip()
        if not new_name or not new_category or not new_quantity.isdigit():
            messagebox.showerror("Error", "Please fill out all fields correctly.", parent=upd_win); return
        conn = get_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.", parent=upd_win); return
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE items SET name=%s, category=%s, stock=%s, status=%s, image_path=%s WHERE name=%s AND category=%s",
                (new_name, new_category, int(new_quantity), new_status, new_image, original_name, original_category)
            )
            log_admin_action(
            admin_name="Admin",  # or use admin["name"] if dynamic
            action=f"Updated item '{new_name}' ({new_category}) — set stock: {new_quantity}, status: {new_status}",
            item_name=new_name)
            conn.commit(); messagebox.showinfo("Success", "Item updated successfully!", parent=upd_win); refresh_callback(); upd_win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=upd_win)
        finally:
            cursor.close(); conn.close()
    actions = tk.Frame(panel, bg=PANEL)
    actions.pack(fill="x", padx=28, pady=(34, 0))
    tk.Button(actions, text="Cancel", bg="#ffffff", fg=TEXT, font=("Arial", 12, "bold"), relief="flat", padx=24, pady=10, command=upd_win.destroy).pack(side="left")
    tk.Button(actions, text="Save Changes", bg=PRIMARY, fg="white", font=("Arial", 12, "bold"), relief="flat", padx=32, pady=10, command=update_item).pack(side="right")
    name_entry.focus_set()
    upd_win.bind("<Escape>", lambda e: upd_win.destroy())


def delete_item(tree, refresh_callback, items_win):
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Please select an item to delete.", parent=items_win)
        return

    # Get selected group name (e.g., Monitor, Router, etc.)
    values = tree.item(selected[0])["values"]
    group_name = values[0]

    # --- Create popup window ---
    popup = tk.Toplevel(items_win)
    popup.title(f"Select {group_name} to Delete")
    popup.geometry("520x420")
    popup.transient(items_win)
    popup.grab_set()
    popup.configure(bg="#f2f2f2")

    tk.Label(
        popup,
        text=f"Select specific {group_name} item to delete:",
        font=("Arial", 12, "bold"),
        bg="#f2f2f2"
    ).pack(pady=10)

    # --- Frame for treeview and scrollbar ---
    frame = tk.Frame(popup, bg="#f2f2f2")
    frame.pack(fill="both", expand=True, padx=10, pady=5)

    columns = ("id", "name", "rfid_code")
    sub_tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
    for col in columns:
        sub_tree.heading(col, text=col.capitalize())
        sub_tree.column(col, width=150, anchor="center")

    # --- Vertical scrollbar ---
    y_scroll = ttk.Scrollbar(frame, orient="vertical", command=sub_tree.yview)
    sub_tree.configure(yscrollcommand=y_scroll.set)
    y_scroll.pack(side="right", fill="y")
    sub_tree.pack(fill="both", expand=True, side="left")

    # --- Load items under this group ---
    conn = get_connection()
    if not conn:
        messagebox.showerror("DB Error", "Cannot connect to database.", parent=popup)
        popup.destroy()
        return

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, name, rfid_code FROM items WHERE name=%s", (group_name,))
        rows = cursor.fetchall()
        for row in rows:
            sub_tree.insert("", "end", values=(row["id"], row["name"], row["rfid_code"]))
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load items: {e}", parent=popup)
    finally:
        cursor.close()
        conn.close()

    # --- Delete selected item ---
    def confirm_delete_selected():
        sub_selected = sub_tree.selection()
        if not sub_selected:
            messagebox.showwarning("Warning", "Please select an item to delete.", parent=popup)
            return

        values = sub_tree.item(sub_selected[0])["values"]
        item_id = values[0]
        item_name = values[1]
        rfid_code = values[2]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{item_name}' (RFID {rfid_code})?",
            parent=popup
        )
        if not confirm:
            return

        conn = get_connection()
        if not conn:
            messagebox.showerror("DB Error", "Cannot connect to database.", parent=popup)
            return

        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("DELETE FROM items WHERE id=%s", (item_id,))
            conn.commit()

            log_admin_action(
                admin_name="Admin",
                action=f"Deleted item '{item_name}' (RFID {rfid_code}, ID {item_id}) from inventory",
                item_name=item_name,
                user_name=None
            )

            messagebox.showinfo(
                "Deleted",
                f"Item '{item_name}' (RFID {rfid_code}) deleted successfully.",
                parent=popup
            )

            popup.destroy()
            refresh_callback()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete item: {e}", parent=popup)
        finally:
            cursor.close()
            conn.close()

    # --- Buttons at bottom ---
    btn_frame = tk.Frame(popup, bg="#f2f2f2")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Delete Selected", bg="#800000", fg="white",
              font=("Arial", 12, "bold"), width=15,
              command=confirm_delete_selected).pack(side="left", padx=10)

    tk.Button(btn_frame, text="Cancel", bg="gray", fg="white",
              font=("Arial", 12, "bold"), width=15,
              command=popup.destroy).pack(side="left", padx=10)


def archive_selected_item(tree):
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Please select an item to archive.")
        return

    values = tree.item(selected[0], "values")
    item_name = values[0]
    item_category = values[1]

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT id, rfid_code, stock, status, category
        FROM items
        WHERE name = %s AND category = %s
    """, (item_name, item_category))
    items = cur.fetchall()
    cur.close()
    conn.close()

    if not items:
        messagebox.showerror("Error", f"No items found for '{item_name}'.")
        return

    popup = tk.Toplevel()
    popup.title(f"Archive {item_name}")
    popup.geometry("500x420")
    popup.configure(bg="#ecf0f1")
    popup.attributes("-topmost", True)

    tk.Label(popup, text=f"Archiving: {item_name}",
             font=("Arial", 16, "bold"), bg="#ecf0f1").pack(pady=10)

    tk.Label(popup, text="Add remarks (reason for archiving):",
             bg="#ecf0f1", font=("Arial", 12)).pack(pady=5)
    remarks_entry = tk.Text(popup, font=("Arial", 12), width=45, height=4)
    remarks_entry.pack(pady=5)

    # --- For Consumables ---
    if item_category.lower() == "consumables":
        item = items[0]
        tk.Label(popup, text=f"Current Stock: {item['stock']}",
                 bg="#ecf0f1", font=("Arial", 12)).pack()
        tk.Label(popup, text="Enter quantity to archive:",
                 bg="#ecf0f1", font=("Arial", 12)).pack(pady=5)
        qty_entry = tk.Entry(popup, font=("Arial", 12), width=10)
        qty_entry.pack(pady=5)

        def confirm_archive_consumable():
            try:
                qty = int(qty_entry.get().strip())
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid quantity.", parent=popup)
                return

            if qty <= 0 or qty > item["stock"]:
                messagebox.showerror("Error", f"Quantity must be between 1 and {item['stock']}.", parent=popup)
                return

            remarks = remarks_entry.get("1.0", "end").strip()
            if not remarks:
                messagebox.showwarning("Missing Remarks", "Please provide a reason for archiving.", parent=popup)
                return

            conn = get_connection()
            cur = conn.cursor()
            try:
                # 🧾 Reduce stock
                cur.execute("UPDATE items SET stock = stock - %s WHERE id = %s", (qty, item["id"]))

                # 🗃 Insert archive record
                cur.execute("""
                    INSERT INTO archived_items (item_id, name, category, rfid_code, remarks, archived_by, archived_at)
                    VALUES (%s, %s, %s, %s, %s, 'Admin', NOW())
                """, (item["id"], item_name, item_category, item["rfid_code"], f"{remarks} (Archived {qty})"))

                conn.commit()
                messagebox.showinfo("Archived", f"Archived {qty} of '{item_name}' successfully!", parent=popup)

                from admin_log import log_admin_action
                log_admin_action(
                    admin_name="Admin",
                    action=f"Archived {qty} of '{item_name}' ({item_category})",
                    item_name=item_name
                )

                popup.destroy()
                tree.event_generate("<<RefreshRequested>>")  # 🔄 Trigger refresh

            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Archiving failed: {e}", parent=popup)
            finally:
                cur.close()
                conn.close()

        tk.Button(popup, text="🗃 Archive", bg="#800000", fg="white",
                  font=("Arial", 12, "bold"), command=confirm_archive_consumable).pack(pady=10)
        tk.Button(popup, text="Cancel", bg="gray", fg="white",
                  font=("Arial", 12, "bold"), command=popup.destroy).pack()
    # --- For Non-Consumables ---
    else:
        tk.Label(popup, text="Select which item to archive:",
                 font=("Arial", 12, "bold"), bg="#ecf0f1").pack(pady=5)
        listbox = tk.Listbox(popup, font=("Arial", 12), width=50, height=10)
        listbox.pack(padx=10, pady=10)

        for i in items:
            listbox.insert("end", f"ID {i['id']} | RFID: {i['rfid_code']} | Status: {i['status']}")

        def confirm_archive_nonconsumable():
            selected_index = listbox.curselection()
            if not selected_index:
                messagebox.showwarning("No Selection", "Please select an item to archive.", parent=popup)
                return

            remarks = remarks_entry.get("1.0", "end").strip()
            if not remarks:
                messagebox.showwarning("Missing Remarks", "Please provide a reason for archiving.", parent=popup)
                return

            selected_item = items[selected_index[0]]
            item_id = selected_item["id"]
            rfid_code = selected_item["rfid_code"]

            conn = get_connection()
            cur = conn.cursor()
            try:
                # 🗃 Insert into archived_items first (safe copy)
                cur.execute("""
                    INSERT INTO archived_items (item_id, name, category, rfid_code, remarks, archived_by, archived_at)
                    SELECT id, name, category, rfid_code, %s, 'Admin', NOW()
                    FROM items WHERE id = %s
                """, (remarks, item_id))

                # 🧹 Then remove it from items table (moved to archive)
                cur.execute("DELETE FROM items WHERE id = %s", (item_id,))

                conn.commit()
                messagebox.showinfo("Archived", f"'{item_name}' ({rfid_code}) moved to archive successfully!", parent=popup)

                from admin_log import log_admin_action
                log_admin_action(
                    admin_name="Admin",
                    action=f"Archived '{item_name}' ({item_category}) — RFID {rfid_code}",
                    item_name=item_name
                )

                popup.destroy()
                tree.event_generate("<<RefreshRequested>>")  # 🔄 Trigger refresh

            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Archiving failed: {e}", parent=popup)
            finally:
                cur.close()
                conn.close()

        tk.Button(popup, text="🗃 Archive", bg="#800000", fg="white",
                  font=("Arial", 12, "bold"), command=confirm_archive_nonconsumable).pack(pady=10)
        tk.Button(popup, text="Cancel", bg="gray", fg="white",
                  font=("Arial", 12, "bold"), command=popup.destroy).pack()

# ---------------- REDESIGNED ADMIN DASHBOARD OVERRIDE ---------------- #
# Placed last so this function overrides the older dashboard above.
ADMIN_DASHBOARD_UI_VERSION = "sidebar-overview-2026-04-30-desktop"
PRIMARY = "#800000"
ACCENT = "#0b4bff"
BG = "#f7e8f5"
PANEL = "#fff7ff"
CARD = "#f4dcff"
TEXT = "#1f1722"
MUTED = "#6f6474"


def _admin_count(cursor, query):
    try:
        cursor.execute(query)
        row = cursor.fetchone()
        if not row:
            return 0
        return (next(iter(row.values())) if isinstance(row, dict) else row[0]) or 0
    except Exception:
        return 0


def _admin_rows(cursor, query):
    try:
        cursor.execute(query)
        return cursor.fetchall()
    except Exception:
        return []


def _admin_stats():
    stats = {
        "users": 0, "faculty": 0, "admins": 0, "items": 0, "stock": 0,
        "available": 0, "borrowed": 0, "pending": 0, "released": 0,
        "returned": 0, "archived_users": 0, "archived_items": 0,
        "low_stock": 0, "types": {"borrow": 0, "reserve": 0, "return": 0},
        "statuses": [], "recent": []
    }
    conn = get_connection()
    if not conn:
        return stats
    cursor = conn.cursor(dictionary=True)
    try:
        stats["users"] = _admin_count(cursor, "SELECT COUNT(*) AS total FROM users WHERE role='user'")
        stats["faculty"] = _admin_count(cursor, "SELECT COUNT(*) AS total FROM users WHERE role='faculty'")
        stats["admins"] = _admin_count(cursor, "SELECT COUNT(*) AS total FROM users WHERE role='admin'")
        stats["items"] = _admin_count(cursor, "SELECT COUNT(*) AS total FROM items")
        stats["stock"] = _admin_count(cursor, "SELECT COALESCE(SUM(stock), 0) AS total FROM items")
        stats["available"] = _admin_count(cursor, "SELECT COUNT(*) AS total FROM items WHERE status IN ('available','partially_reserved')")
        stats["borrowed"] = _admin_count(cursor, "SELECT COUNT(*) AS total FROM items WHERE status IN ('borrowed','reserved')")
        stats["pending"] = _admin_count(cursor, "SELECT COUNT(*) AS total FROM transactions WHERE status='pending'")
        stats["released"] = _admin_count(cursor, """
            SELECT COUNT(*) AS total
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.status='released'
            AND t.type IN ('borrow','reserve')
            AND i.category != 'Consumables'
        """)
        stats["returned"] = _admin_count(cursor, """
            SELECT COUNT(*) AS total
            FROM transactions t
            JOIN items i ON t.item_id = i.id
            WHERE t.status='returned'
            AND t.type IN ('borrow','reserve')
            AND i.category != 'Consumables'
        """)
        stats["archived_users"] = _admin_count(cursor, "SELECT COUNT(*) AS total FROM archived_users")
        stats["archived_items"] = _admin_count(cursor, "SELECT COUNT(*) AS total FROM archived_items")
        stats["low_stock"] = _admin_count(cursor, "SELECT COUNT(*) AS total FROM items WHERE stock <= 2")
        for row in _admin_rows(cursor, "SELECT type, COUNT(*) AS total FROM transactions GROUP BY type"):
            stats["types"][row["type"]] = row["total"]
        stats["statuses"] = _admin_rows(cursor, "SELECT status, COUNT(*) AS total FROM transactions GROUP BY status ORDER BY total DESC LIMIT 6")
        stats["recent"] = _admin_rows(cursor, """
            SELECT t.type, t.status, t.quantity, i.name AS item_name, u.name AS user_name
            FROM transactions t
            LEFT JOIN items i ON t.item_id = i.id
            LEFT JOIN users u ON t.user_id = u.id
            ORDER BY t.created_at DESC
            LIMIT 5
        """)
    finally:
        cursor.close()
        conn.close()
    return stats


def _clear_admin_frame(frame):
    for child in frame.winfo_children():
        child.destroy()


def _stat_card(parent, title, value, note, row, column, bg=CARD):
    card = tk.Frame(parent, bg=bg, highlightbackground="#d8b9e4", highlightthickness=1)
    card.grid(row=row, column=column, padx=8, pady=8, sticky="nsew")
    tk.Label(card, text=title, bg=bg, fg=TEXT, font=("Arial", 12, "bold"), anchor="w").pack(fill="x", padx=18, pady=(14, 2))
    tk.Label(card, text=str(value), bg=bg, fg="#09060a", font=("Arial", 25, "bold"), anchor="w").pack(fill="x", padx=18)
    tk.Label(card, text=note, bg=bg, fg=MUTED, font=("Arial", 10), anchor="w").pack(fill="x", padx=18, pady=(2, 14))


def _draw_chart(canvas, values):
    canvas.delete("all")
    width = int(canvas["width"])
    height = int(canvas["height"])
    pad = 34
    labels = list(values.keys())
    counts = [int(values[label] or 0) for label in labels]
    max_count = max(counts + [1])
    colors = [ACCENT, "#ff5a1f", PRIMARY]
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
        canvas.create_text((x1 + x2) // 2, y1 - 10, text=str(counts[index]), fill=TEXT, font=("Arial", 10, "bold"))
        canvas.create_text((x1 + x2) // 2, height - 14, text=label.title(), fill=TEXT, font=("Arial", 10))


def _status_list(parent, statuses):
    if not statuses:
        tk.Label(parent, text="No transactions yet", bg=PANEL, fg=MUTED, font=("Arial", 12)).pack(anchor="w", padx=18, pady=10)
        return
    max_total = max([row["total"] for row in statuses] + [1])
    for row in statuses:
        line = tk.Frame(parent, bg=PANEL)
        line.pack(fill="x", padx=18, pady=6)
        label = str(row["status"]).replace("_", " ").title()
        tk.Label(line, text=label, bg=PANEL, fg=TEXT, font=("Arial", 11, "bold"), width=16, anchor="w").pack(side="left")
        bar_wrap = tk.Frame(line, bg="#ead7ef", height=12)
        bar_wrap.pack(side="left", fill="x", expand=True, padx=8)
        tk.Frame(bar_wrap, bg=ACCENT, height=12).place(relx=0, rely=0, relheight=1, relwidth=max(row["total"] / max_total, 0.05))
        tk.Label(line, text=str(row["total"]), bg=PANEL, fg=TEXT, font=("Arial", 11, "bold"), width=4).pack(side="right")


def _show_overview(content_frame, admin, force=True, refresh_token=None):
    if not content_frame.winfo_exists():
        return

    if refresh_token is None:
        refresh_token = object()
        content_frame._overview_refresh_token = refresh_token

    def schedule_next():
        if content_frame.winfo_exists() and getattr(content_frame, "_overview_refresh_token", None) is refresh_token:
            content_frame.after(5000, lambda: _show_overview(content_frame, admin, force=False, refresh_token=refresh_token))

    stats = _admin_stats()
    snapshot = repr(stats)
    if not force and getattr(content_frame, "_overview_snapshot", None) == snapshot:
        schedule_next()
        return

    content_frame._overview_snapshot = snapshot
    _clear_admin_frame(content_frame)
    header = tk.Frame(content_frame, bg=BG)
    header.pack(fill="x", padx=20, pady=(18, 6))
    tk.Label(header, text="Dashboard Overview", bg=BG, fg=TEXT, font=("Arial", 24, "bold")).pack(side="left")

    summary = tk.Frame(content_frame, bg=BG)
    summary.pack(fill="x", padx=12, pady=4)
    for col in range(4):
        summary.grid_columnconfigure(col, weight=1)
    _stat_card(summary, "No. of Users", stats["users"] + stats["faculty"], f"{stats['faculty']} faculty, {stats['admins']} admin", 0, 0)
    _stat_card(summary, "No. of Items", stats["items"], f"{stats['stock']} total stock", 0, 1)
    _stat_card(summary, "Pending Requests", stats["pending"], "needs admin review", 0, 2, "#f7d8e8")
    _stat_card(summary, "Archived Records", stats["archived_users"] + stats["archived_items"], "users and items", 0, 3)

    middle = tk.Frame(content_frame, bg=BG)
    middle.pack(fill="both", expand=True, padx=20, pady=8)
    middle.grid_columnconfigure(0, weight=2)
    middle.grid_columnconfigure(1, weight=1)
    middle.grid_columnconfigure(2, weight=1)
    middle.grid_rowconfigure(0, weight=1)

    chart_panel = tk.Frame(middle, bg=PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    chart_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
    tk.Label(chart_panel, text="Transaction Types", bg=PANEL, fg=TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(14, 4))
    chart = tk.Canvas(chart_panel, width=430, height=230, bg=PANEL, highlightthickness=0)
    chart.pack(fill="both", expand=True, padx=12, pady=(0, 12))
    _draw_chart(chart, stats["types"])

    item_panel = tk.Frame(middle, bg=PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    item_panel.grid(row=0, column=1, sticky="nsew", padx=10)
    tk.Label(item_panel, text="Inventory Summary", bg=PANEL, fg=TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(14, 8))
    for label, value in (("Available Items", stats["available"]), ("Reserved/Borrowed", stats["borrowed"]), ("Low Stock Items", stats["low_stock"]), ("Released Records", stats["released"]), ("Returned Records", stats["returned"])):
        row = tk.Frame(item_panel, bg=PANEL)
        row.pack(fill="x", padx=18, pady=8)
        tk.Label(row, text=label, bg=PANEL, fg=MUTED, font=("Arial", 11), anchor="w").pack(side="left")
        tk.Label(row, text=str(value), bg=PANEL, fg=TEXT, font=("Arial", 15, "bold"), anchor="e").pack(side="right")

    status_panel = tk.Frame(middle, bg=PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    status_panel.grid(row=0, column=2, sticky="nsew", padx=(10, 0))
    tk.Label(status_panel, text="Status Breakdown", bg=PANEL, fg=TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(14, 8))
    _status_list(status_panel, stats["statuses"])

    recent_panel = tk.Frame(content_frame, bg=PANEL, highlightbackground="#d8b9e4", highlightthickness=1)
    recent_panel.pack(fill="x", padx=20, pady=(4, 20))
    tk.Label(recent_panel, text="Recent Activity", bg=PANEL, fg=TEXT, font=("Arial", 16, "bold")).pack(anchor="w", padx=18, pady=(12, 4))
    if stats["recent"]:
        for row in stats["recent"]:
            text = f"{row.get('user_name') or 'Unknown'} - {row.get('type', '').title()} {row.get('quantity') or 1} x {row.get('item_name') or 'Item'} ({row.get('status')})"
            tk.Label(recent_panel, text=text, bg=PANEL, fg=MUTED, font=("Arial", 11), anchor="w").pack(fill="x", padx=18, pady=3)
    else:
        tk.Label(recent_panel, text="No recent activity", bg=PANEL, fg=MUTED, font=("Arial", 11), anchor="w").pack(fill="x", padx=18, pady=(3, 12))
    schedule_next()


def open_admin_dashboard(root, admin):
    print(f"Loading admin dashboard UI: {ADMIN_DASHBOARD_UI_VERSION}")
    win = tk.Toplevel(root)
    win.title("Admin Dashboard")
    win.withdraw()
    win.configure(bg=BG)

    shell = tk.Frame(win, bg=BG)
    shell.pack(fill="both", expand=True)
    sidebar = tk.Frame(shell, bg="#fff1fb", width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg="#fff1fb")
    brand.pack(fill="x", pady=(28, 26), padx=22)
    tk.Label(brand, text="INVENTORY", bg="#fff1fb", fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg="#fff1fb", fg=ACCENT, font=("Arial", 22, "bold")).pack(side="right")

    content = tk.Frame(shell, bg=BG)
    content.pack(side="left", fill="both", expand=True)
    topbar = tk.Frame(content, bg=BG, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text=f"Welcome, {admin['name']} (Admin)", bg=BG, fg=TEXT, font=("Arial", 22, "bold"), anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="System Admin", bg="#ffffff", fg=TEXT, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    main_area = tk.Frame(content, bg=BG)
    main_area.pack(fill="both", expand=True)

    btn_style = {"font": ("Arial", 15, "bold"), "width": 20, "height": 2, "relief": "flat", "bd": 0, "anchor": "w", "padx": 24, "activebackground": "#ead7ef", "activeforeground": ACCENT}
    nav_buttons = []

    def add_nav(text, command, active=False):
        button = tk.Button(sidebar, text=text, bg="#d9c7ff" if active else "#fff1fb", fg=ACCENT if active else TEXT, command=command, **btn_style)
        button.pack(fill="x", padx=20, pady=6)
        nav_buttons.append(button)
        return button

    def set_active(active_button):
        for button in nav_buttons:
            button.configure(bg="#fff1fb", fg=TEXT)
        active_button.configure(bg="#d9c7ff", fg=ACCENT)

    overview_button = add_nav("Overview", lambda: None, active=True)
    overview_button.configure(command=lambda: [set_active(overview_button), _show_overview(main_area, admin)])
    add_nav("Manage Users", lambda: open_manage_users(win, admin))
    add_nav("Manage Items", lambda: open_manage_items(win, admin))
    add_nav("Transactions", lambda: open_admin_transactions(win, admin))
    add_nav("Archives", lambda: open_archived_users(win))

    footer = tk.Frame(sidebar, bg="#fff1fb")
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Logout", bg=PRIMARY, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=lambda: logout_and_return(win, root)).pack(fill="x")
    _show_overview(main_area, admin)
    win.bind("<Escape>", lambda e: win.destroy())
    win.update_idletasks()
    win.attributes("-fullscreen", True)
    win.deiconify()
    win.lift()
    win.focus_force()
