Recipe Manager — Flask demo server

This folder contains a small Flask web app that demonstrates the `recipe_manager` schema and lets you browse ingredients, recipes, add items to a cart and checkout (which creates shopping lists in the database).

Files of interest
- `app.py` — Flask server. Edit DB_CONFIG at the top to set host/user/password/database if needed.
- `db.py` — database helper functions used by `app.py`.
- `templates/` — Jinja2 HTML templates used by the site.
- `static_site/` — a separate static demo (runs completely in the browser) if you prefer no server.
- `requirements.txt` — Python dependencies (Flask + mysql-connector-python).

Quick setup (PowerShell)

1) Import the SQL dump into your MySQL server (PowerShell treats `<` specially). Use one of these methods:

Option A — run via cmd.exe (works from PowerShell):

```powershell
cmd /c "mysql -u root -p recipe_manager < \"C:\Users\viraj\Downloads\recipe_manager.sql\""
```

Option B — pipe the file into mysql from PowerShell:

```powershell
Get-Content "C:\Users\viraj\Downloads\recipe_manager.sql" | mysql -u root -p recipe_manager
```

2) Create and activate a virtual environment and install dependencies:

```powershell
cd "C:\Users\viraj\Documents\DBMS mini project\recipe_gui"
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3) Edit DB credentials if needed: open `app.py` and change `DB_CONFIG` (host/user/password/database).

4) Run the server:

```powershell
python app.py
```

Open http://127.0.0.1:5000 in your browser.

Notes and gotchas
- The SQL dump's trigger references `ShoppingList` while the actual table name is `shoppinglist`. On case-sensitive MySQL installations that may cause import errors — if so, edit the dump and make the trigger reference the lowercase table name before importing.
- The Flask app uses a demo `UserID=1` for checkout by default. You can change that in `app.py`.

Next improvements you might want
- Add login/authentication and select real users at checkout.
- Hook the UI to the `use_recipe` transaction (deduct inventory when preparing a recipe).
- Add tests and Dockerfile for easier deployment.

If you want, I can now run a quick local check script (create a small Python script) to verify DB connectivity using the credentials you provide, or I can finish wiring the app to also decrement inventory on checkout. Which would you prefer?
