E-BORROW INVENTORY SYSTEM USER MANUAL
=====================================

System Name:
E-Borrow: An RFID-Based Inventory Management System

Purpose:
This system manages RFID-based borrowing, returning, reserving, item inventory, users, archives, and transaction records.


1. BEFORE USING THE SYSTEM
--------------------------

Make sure these are ready:

1. The MySQL/XAMPP database server is running.
2. The database connection in db.py is correct.
3. The RFID scanner is connected.
4. The user, faculty, or admin RFID card is already registered.
5. The application is opened using:

   python main.py


2. LOGIN USING RFID
-------------------

1. Open the inventory system.
2. Wait for the screen that says "Please scan your RFID card".
3. Scan your RFID card.
4. The system will check your account role.
5. You will be redirected to the correct dashboard:

   - Admin Dashboard
   - Faculty Dashboard
   - User Dashboard

If the system says "Access Denied: Unknown RFID", the RFID card is not registered in the database.


3. ADMIN DASHBOARD
------------------

The Admin Dashboard is used to manage users, inventory items, requests, releases, returns, archives, and reports.

Main admin menus:

1. Manage Users
2. Manage Items
3. Transactions
4. Archives
5. Logout


3.1 MANAGE USERS
----------------

Use this section to register, update, search, and archive users or faculty accounts.

To register a user:

1. Open "Manage Users".
2. Click "Register User".
3. Enter the user's name.
4. Enter or scan the RFID code.
5. Select the role:

   - user
   - faculty

6. Enter the section if needed.
7. Click "Register".

To update a user:

1. Open "Manage Users".
2. Select the user from the table.
3. Click "Update User".
4. Edit the details.
5. Click "Save Changes".

To archive a user:

1. Open "Manage Users".
2. Select the user.
3. Click "Add to Archive".
4. Confirm the action.

Archived users are removed from the active user list but can still be viewed in Archives.


3.2 MANAGE ITEMS
----------------

Use this section to add, update, delete, archive, and monitor inventory items.

To add an item:

1. Open "Manage Items".
2. Click "Add Item".
3. Enter the item name.
4. Select or enter the category.
5. Enter the quantity or stock.
6. Select the item status if needed.
7. Browse and attach an item image if available.
8. Click the add/save button.
9. Scan the RFID tag when prompted.

For consumable items:

- One RFID scan may represent the item stock quantity.

For non-consumable items:

- Scan one RFID tag per physical item.

To update an item:

1. Open "Manage Items".
2. Select the item from the table.
3. Click "Update Item".
4. Edit the name, category, stock, status, or image.
5. Save the changes.

To delete an item:

1. Open "Manage Items".
2. Select the item.
3. Click "Delete Item".
4. Confirm the deletion.

To archive an item:

1. Open "Manage Items".
2. Right-click or select the item.
3. Choose "Archive Item".
4. Enter remarks if required.
5. Confirm the archive action.


3.3 TRANSACTIONS
----------------

The Transactions section is where admins approve requests, release items, confirm returns, view history, and check admin logs.

Tabs include:

1. Requests
2. For Release
3. For Return
4. History
5. Admin Logs

To approve or reject borrow/reserve/return requests:

1. Open "Transactions".
2. Go to "Requests".
3. Select the user with a pending request.
4. Review the requested items.
5. Select the items.
6. Click "Approve Selected" or "Reject Selected".

To release approved items:

1. Open "Transactions".
2. Go to "For Release".
3. Select the user with approved items.
4. Select the item to release.
5. Click "Scan RFID to Release Selected".
6. Scan the correct RFID tag.
7. Wait for the success message.

To confirm returned items:

1. Open "Transactions".
2. Go to "For Return".
3. Select the user with approved return items.
4. Select the returned item.
5. Click "Scan RFID to Confirm Return".
6. Scan the RFID tag of the returned item.
7. Wait for the success message.

To view records:

1. Open "Transactions".
2. Go to "History".
3. Search, filter, view reports, or export records if needed.

To view admin activity:

1. Open "Transactions".
2. Go to "Admin Logs".
3. Review admin actions such as user registration, item updates, approvals, releases, and archives.


3.4 ARCHIVES
------------

Use Archives to view, restore, or permanently delete archived users and items.

Archived Users:

1. Open "Archives".
2. Select "Archived Users".
3. Right-click a user or use the available action buttons.
4. Choose:

   - View History
   - Restore
   - Delete Permanently

Archived Items:

1. Open "Archives".
2. Select "Archived Items".
3. Select an item.
4. Choose:

   - Restore Item
   - Permanently Delete

Warning:
Permanent deletion cannot be easily recovered. Use it only when the record is no longer needed.


4. USER DASHBOARD
-----------------

The User Dashboard is used by regular users to borrow items, return borrowed items, view cart items, view notifications, and check history.

Main user menus:

1. Borrow Items
2. Return Items
3. My Cart
4. History
5. Notifications
6. Logout


4.1 BORROW ITEMS
----------------

To borrow an item:

1. Open "Borrow Items".
2. Choose a category.
3. Search or browse available items.
4. Select the item.
5. Click "Add Selected to Cart".
6. Open "My Cart".
7. Review the cart.
8. Adjust quantity if allowed.
9. Click "Send Borrow Request".

The request will be sent to the admin for approval.


4.2 MY CART
-----------

Use My Cart to review selected borrow items before sending a request.

Available actions:

1. Increase or decrease quantity.
2. Remove items.
3. Send Borrow Request.
4. Open Reserve Cart if available.

After sending a request, wait for admin approval and release.


4.3 RETURN ITEMS
----------------

To return borrowed items:

1. Open "Return Items".
2. Select the released or borrowed item you want to return.
3. Click "Send Return Request".
4. Wait for admin approval.
5. Bring the physical item to the admin.
6. Admin will scan the RFID tag to confirm the return.


4.4 HISTORY
-----------

Use History to view previous transactions.

Tabs include:

1. Borrow History
2. Return History

Common statuses:

- Pending: Request is waiting for admin review.
- Approved: Request was approved but item is not yet released.
- Rejected: Request was denied.
- Released: Item was released by the admin.
- Returned: Item was returned successfully.
- Return Pending: Return request is waiting for admin review.
- Return Approved: Return was approved and waiting for RFID confirmation.
- Return Rejected: Return request was denied.


5. FACULTY DASHBOARD
--------------------

The Faculty Dashboard is similar to the User Dashboard but includes reserve features.

Main faculty menus:

1. Borrow Items
2. Return Items
3. Reserve Items
4. My Cart
5. History
6. Notifications
7. Logout


5.1 BORROW ITEMS
----------------

Faculty can borrow items using the same process as regular users:

1. Open "Borrow Items".
2. Select a category.
3. Add items to cart.
4. Open "My Cart".
5. Send the borrow request.
6. Wait for admin approval and release.


5.2 RESERVE ITEMS
-----------------

To reserve an item:

1. Open "Reserve Items".
2. Search or browse available items.
3. Select the item.
4. Click "Reserve Selected".
5. Open "My Reserve Cart".
6. Review the reserved items.
7. Set the needed date or time if the system asks for it.
8. Click "Send Reserve Request".

The admin must approve the reservation before it becomes valid.


5.3 RETURN ITEMS
----------------

To return faculty borrowed items:

1. Open "Return Items".
2. Select the item to return.
3. Send a return request.
4. Wait for admin approval.
5. Bring the item to the admin for RFID confirmation.


5.4 HISTORY
-----------

Faculty history includes:

1. Borrow History
2. Return History
3. Reserve History

Use this section to track pending, approved, released, returned, reserved, rejected, or expired requests.


6. NOTIFICATIONS
----------------

Notifications show updates about requests and transactions.

Use notifications to check:

1. Approved requests.
2. Rejected requests.
3. Released items.
4. Return updates.
5. Reservation updates.

Open the notification button from the dashboard top bar.


7. LOGOUT
---------

To log out:

1. Click "Logout" on the dashboard.
2. The system returns to the RFID login screen.
3. The next user may scan their RFID card.


8. COMMON ERRORS AND FIXES
--------------------------

Error: Cannot connect to database

Possible fixes:

1. Start MySQL in XAMPP.
2. Check the host, port, user, password, and database in db.py.
3. Make sure the PC and Raspberry Pi are on the same network.
4. Make sure the MySQL user has permission from the Pi IP address.

Error: Access denied for user

Possible fixes:

1. Check the MySQL username and password.
2. Grant database privileges to the user.
3. If connecting from Raspberry Pi, allow the Pi IP in MySQL.

Example:

GRANT SELECT, INSERT, UPDATE, DELETE
ON inventory_db.*
TO 'pi1'@'192.168.0.132';

FLUSH PRIVILEGES;

Error: Unknown RFID

Possible fixes:

1. Register the RFID card in Manage Users.
2. Check if the RFID scanner is typing the correct code.
3. Make sure the user is not archived.

Error: RFID already exists

Possible fixes:

1. Use a different RFID card/tag.
2. Check if the RFID already belongs to an active user or item.
3. Check archived records before restoring items.

Error: Item cannot be borrowed

Possible fixes:

1. Check if stock is available.
2. Check if the item is already borrowed, reserved, unavailable, or archived.
3. Ask the admin to update the item status.


9. RECOMMENDED DAILY WORKFLOW
-----------------------------

Admin:

1. Start XAMPP/MySQL.
2. Open the inventory system.
3. Scan admin RFID.
4. Check pending requests.
5. Approve or reject requests.
6. Release approved items by RFID scan.
7. Confirm returned items by RFID scan.
8. Review history and logs at the end of the day.

User:

1. Scan RFID.
2. Borrow items through cart.
3. Wait for admin approval.
4. Claim released items from admin.
5. Return items through return request.
6. Check History for status updates.

Faculty:

1. Scan RFID.
2. Borrow or reserve items.
3. Send requests.
4. Wait for admin approval.
5. Return items when finished.
6. Check History and Notifications.


10. IMPORTANT NOTES
-------------------

1. Do not share RFID cards.
2. Do not delete records unless you are sure they are no longer needed.
3. Always use Archive before permanent deletion when possible.
4. Keep the database running before opening the system.
5. If using Raspberry Pi, db.py should use the PC MySQL IP address if the database is hosted on the PC.
6. If the app runs on the same PC as XAMPP, localhost may be used as the database host.
