"""DB helper functions for the Flask web app.

Requires: mysql-connector-python
"""
import mysql.connector
from mysql.connector import Error


def get_connection(config):
    """Return a new connection using config dict with keys: host, user, password, database, port (optional)"""
    return mysql.connector.connect(
        host=config.get("host", "localhost"),
        user=config.get("user", "root"),
        password=config.get("password", ""),
        database=config.get("database", "recipe_manager"),
        port=config.get("port", 3306),
    )


def list_ingredients(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT IngredientID, Name, Unit, Calories, QuantityAvailable FROM ingredient ORDER BY IngredientID")
    rows = cur.fetchall()
    cur.close()
    return rows


def get_ingredient(conn, ingredient_id):
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT IngredientID, Name, Unit, Calories, QuantityAvailable FROM ingredient WHERE IngredientID=%s", (ingredient_id,))
    row = cur.fetchone()
    cur.close()
    return row


def list_recipes(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT RecipeID, Name, CookingTime, Servings, Category, UserID FROM recipe ORDER BY RecipeID")
    rows = cur.fetchall()
    cur.close()
    return rows


def get_recipe_ingredients(conn, recipe_id):
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT ri.IngredientID, i.Name, i.Unit, ri.Quantity FROM recipe_ingredient ri JOIN ingredient i ON ri.IngredientID=i.IngredientID WHERE ri.RecipeID=%s",
        (recipe_id,)
    )
    rows = cur.fetchall()
    cur.close()
    return rows


def create_shoppinglist(conn, user_id, items):
    """Create a shoppinglist and listitems. items: list of {IngredientID, Quantity, Price}
    Returns new ListID.
    """
    cur = conn.cursor()
    try:
        # Start by inserting the shopping list
        cur.execute("INSERT INTO shoppinglist (UserID, DateCreated, TotalCost) VALUES (%s, CURDATE(), %s)", (user_id, 0.0))
        lid = cur.lastrowid

        # Insert items and decrement ingredient inventory
        for it in items:
            iid = it['IngredientID']
            qty = it['Quantity']
            price = it.get('Price', 0.0)
            cur.execute("INSERT INTO listitems (ListID, IngredientID, Quantity, Price) VALUES (%s, %s, %s, %s)", (lid, iid, qty, price))
            # decrement available quantity if ingredient exists
            cur.execute("UPDATE ingredient SET QuantityAvailable = QuantityAvailable - %s WHERE IngredientID = %s", (qty, iid))

        conn.commit()
        return lid
    except Error:
        conn.rollback()
        raise
    finally:
        cur.close()


def list_shoppinglists(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT ListID, UserID, DateCreated, TotalCost FROM shoppinglist ORDER BY ListID")
    rows = cur.fetchall()
    cur.close()
    return rows


def get_listitems(conn, list_id):
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT li.ListItemsID, li.IngredientID, i.Name, li.Quantity, li.Price FROM listitems li JOIN ingredient i ON li.IngredientID=i.IngredientID WHERE li.ListID=%s", (list_id,))
    rows = cur.fetchall()
    cur.close()
    return rows
