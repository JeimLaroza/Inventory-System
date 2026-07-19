def sync_treeview(tree, rows, key_index=0, item_ids=None):
    """Update a Treeview without clearing every row."""
    if not tree.winfo_exists():
        return

    def normalize(values):
        return tuple("" if value is None else str(value) for value in values)

    selected = set(tree.selection())
    yview = tree.yview()
    existing = set(tree.get_children())
    incoming = set()

    item_ids = item_ids or []

    for index, row in enumerate(rows):
        values = tuple(row)
        item_id = str(item_ids[index] if index < len(item_ids) else values[key_index])
        incoming.add(item_id)

        if item_id in existing:
            if normalize(tree.item(item_id, "values")) != normalize(values):
                tree.item(item_id, values=values)
        else:
            tree.insert("", "end", iid=item_id, values=values)

    for item_id in existing - incoming:
        tree.delete(item_id)

    keep_selected = [item_id for item_id in selected if item_id in incoming]
    if keep_selected:
        tree.selection_set(keep_selected)

    if yview:
        tree.yview_moveto(yview[0])
#Coder: Jeim Stoffel V. Laroza