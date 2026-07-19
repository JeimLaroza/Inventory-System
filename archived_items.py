import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from db import get_connection
from admin_log import log_admin_action  # make sure this is imported
import datetime


def open_archived_items(root):
    """Open the Archived Items window (fullscreen)."""
    win = tk.Toplevel(root)
    win.title("📦 Archived Items")
    win.attributes("-fullscreen", True)
    primary = "#800000"
    accent = "#0b4bff"
    bg = "#f7e8f5"
    panel = "#fff7ff"
    text = "#1f1722"
    muted = "#6f6474"
    win.configure(bg=bg)

    style = ttk.Style(win)
    style.theme_use("default")
    style.configure("Archive.Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=text, rowheight=34, font=("Arial", 11), borderwidth=0)
    style.configure("Archive.Treeview.Heading", background="#f4dcff", foreground=text, font=("Arial", 11, "bold"), relief="flat")
    style.map("Archive.Treeview", background=[("selected", "#d9c7ff")], foreground=[("selected", text)])

    shell = tk.Frame(win, bg=bg)
    shell.pack(fill="both", expand=True)

    sidebar = tk.Frame(shell, bg="#fff1fb", width=300)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg="#fff1fb")
    brand.pack(fill="x", pady=(28, 24), padx=22)
    tk.Label(brand, text="INVENTORY", bg="#fff1fb", fg="#111111", font=("Arial", 18, "bold")).pack(side="left")
    tk.Label(brand, text="<", bg="#fff1fb", fg=accent, font=("Arial", 22, "bold")).pack(side="right")
    tk.Label(sidebar, text="Archives", bg="#fff1fb", fg=accent, font=("Arial", 16, "bold"), anchor="w").pack(fill="x", padx=24, pady=(8, 18))

    nav_style = {"font": ("Arial", 15, "bold"), "width": 20, "height": 2, "relief": "flat", "bd": 0, "anchor": "w", "padx": 24, "activebackground": "#ead7ef", "activeforeground": accent}
    tk.Button(sidebar, text="Archived Items", bg="#d9c7ff", fg=accent, command=lambda: None, **nav_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Restore Item", bg="#fff1fb", fg=text, command=lambda: restore_selected_item(tree, win), **nav_style).pack(fill="x", padx=20, pady=6)
    tk.Button(sidebar, text="Permanently Delete", bg="#fff1fb", fg=text, command=lambda: permanently_delete_item(tree, win), **nav_style).pack(fill="x", padx=20, pady=6)

    footer = tk.Frame(sidebar, bg="#fff1fb")
    footer.pack(side="bottom", fill="x", padx=20, pady=24)
    tk.Button(footer, text="Back", bg=primary, fg="white", font=("Arial", 15, "bold"), relief="flat", bd=0, height=2, command=win.destroy).pack(fill="x")

    content = tk.Frame(shell, bg=bg)
    content.pack(side="left", fill="both", expand=True)

    topbar = tk.Frame(content, bg=bg, height=92)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    tk.Label(topbar, text="Archived Items", font=("Arial", 24, "bold"), bg=bg, fg=text, anchor="w").pack(side="left", padx=24, fill="y")
    tk.Label(topbar, text="Archive", bg="#ffffff", fg=text, font=("Arial", 12, "bold"), padx=24, pady=10).pack(side="right", padx=24)

    search_frame = tk.Frame(content, bg=bg)
    search_frame.pack(fill="x", padx=24, pady=(0, 10))
    search_box = tk.Frame(search_frame, bg="#ffffff", highlightbackground="#d8b9e4", highlightthickness=1)
    search_box.pack(side="left", fill="x", expand=True)
    tk.Label(search_box, text="Search", bg="#ffffff", fg=muted, font=("Arial", 12, "bold")).pack(side="left", padx=(14, 8), pady=10)
    search_var = tk.StringVar()
    search_entry = tk.Entry(search_box, textvariable=search_var, font=("Arial", 13), relief="flat", bg="#ffffff", fg=text)
    search_entry.pack(side="left", fill="x", expand=True, padx=(0, 14), pady=10)
    tk.Button(search_frame, text="Search", bg=primary, fg="white", font=("Arial", 12, "bold"), relief="flat", padx=18, pady=9, command=lambda: load_archived(search_var.get().strip())).pack(side="left", padx=(12, 5))
    tk.Button(search_frame, text="Reset", bg=primary, fg="white", font=("Arial", 12, "bold"), relief="flat", padx=18, pady=9, command=lambda: load_archived("")).pack(side="left", padx=5)

    frame = tk.Frame(content, bg=panel, highlightbackground="#d8b9e4", highlightthickness=1)
    frame.pack(fill="both", expand=True, padx=24, pady=(0, 24))

    cols = ("id", "item_name", "category", "rfid_code", "remarks", "archived_by", "archived_at")
    tree = ttk.Treeview(frame, columns=cols, show="headings", height=25, style="Archive.Treeview")
    for col in cols:
        tree.heading(col, text=col.replace("_", " ").title())
        tree.column(col, width=180, anchor="center")
    tree.pack(fill="both", expand=True, side="left", padx=14, pady=14)
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y", pady=14)
    # Context menu (Right-Click)
    menu = tk.Menu(win, tearoff=0)
    menu.add_command(label="🟢 Restore Item", command=lambda: restore_selected_item(tree, win))
    menu.add_command(label="🗑️ Delete Permanently", command=lambda: permanently_delete_item(tree, win))
    #Coder: Jeim Stoffel V. Laroza

    def show_context_menu(event):
        try:
            tree.selection_set(tree.identify_row(event.y))
            menu.post(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    tree.bind("<Button-3>", show_context_menu)

    # Load archived items
    def load_archived(search_text=""):
        for row in tree.get_children():
            tree.delete(row)
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT id, name AS item_name, category, rfid_code, remarks, archived_by, archived_at
            FROM archived_items
            ORDER BY archived_at DESC
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()

        for r in rows:
            if search_text.lower() in r["item_name"].lower() or not search_text:
                tree.insert("", "end", values=(
                    r["id"], r["item_name"], r["category"],
                    r["rfid_code"], r["remarks"], r["archived_by"],
                    r["archived_at"].strftime("%Y-%m-%d %H:%M:%S") if r["archived_at"] else "—"
                ))
                
    def restore_selected_item(tree, parent):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an archived item to restore.", parent=parent)
            return

        values = tree.item(selected[0], "values")
        archive_id = values[0]
        item_name = values[1]
        category = values[2]
        rfid = values[3]

        confirm = messagebox.askyesno(
            "Confirm Restore",
            f"Are you sure you want to restore '{item_name}' back to active inventory?",
            parent=parent
        )
        if not confirm:
            return

        conn = get_connection()
        cur = conn.cursor()
        try:
            # --- RFID Duplicate Check ---
            cur.execute("SELECT rfid_code FROM archived_items WHERE id=%s", (archive_id,))
            rfid_to_restore = cur.fetchone()[0]  # Get the RFID of the item being restored

            cur.execute("SELECT COUNT(*) FROM items WHERE rfid_code=%s", (rfid_to_restore,))
            exists = cur.fetchone()[0]

            if exists > 0:
                messagebox.showwarning(
                    "Duplicate RFID Detected",
                    f"Cannot restore '{item_name}' because RFID {rfid_to_restore} already exists in active inventory.",
                    parent=parent
                )
                conn.rollback()
                return

            # Move from archived_items back to items table
            cur.execute("""
                INSERT INTO items (name, category, stock, status, image_path, rfid_code)
                SELECT name, category, 1, 'available', NULL, rfid_code
                FROM archived_items WHERE id=%s
            """, (archive_id,))
            
            # Delete from archive table
            cur.execute("DELETE FROM archived_items WHERE id=%s", (archive_id,))
            conn.commit()

            messagebox.showinfo("Restored", f"Item '{item_name}' successfully restored!", parent=parent)

            # Log admin action
            log_admin_action(
                admin_name="Admin",
                action=f"Restored archived item '{item_name}' ({category})",
                item_name=item_name
            )

            # Refresh table
            if exists > 0:
                messagebox.showwarning(
                    "Duplicate RFID Detected",
                    f"Cannot restore '{item_name}' because RFID {rfid_to_restore} already exists in active inventory.",
                    parent=parent
                )
                conn.rollback()

                # ✅ Add this refresh here too
                for row in tree.get_children():
                    tree.delete(row)
                load_archived()

                return


        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Restore failed: {e}", parent=parent)
        finally:
            cur.close()
            conn.close()
    def permanently_delete_item(tree, parent):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an archived item to delete permanently.", parent=parent)
            return

        values = tree.item(selected[0], "values")
        archive_id = values[0]
        item_name = values[1]
        category = values[2]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"⚠️ This will permanently remove '{item_name}' from the system.\nThis action cannot be undone.\n\nProceed?",
            parent=parent
        )
        if not confirm:
            return

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("DELETE FROM archived_items WHERE id=%s", (archive_id,))
            conn.commit()

            messagebox.showinfo("Deleted", f"Item '{item_name}' permanently deleted.", parent=parent)

            # Log admin action
            log_admin_action(
                admin_name="Admin",
                action=f"Permanently deleted archived item '{item_name}' ({category})",
                item_name=item_name
            )

            # Refresh table
            for row in tree.get_children():
                tree.delete(row)
            load_archived()


        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Delete failed: {e}", parent=parent)
        finally:
            cur.close()
            conn.close()
    # Initial load
    load_archived()
