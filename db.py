import mysql.connector
from mysql.connector import Error

def get_connection(config):
    return mysql.connector.connect(
        host=config.get("host", "localhost"),
        user=config.get("user", "root"),
        password=config.get("password", ""),
        database=config.get("database", "recipe_manager"),
        port=config.get("port", 3306),
    )

# -------- INGREDIENTS --------
def list_ingredients(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT IngredientID, Name, Unit, Calories, QuantityAvailable
        FROM ingredient
        ORDER BY IngredientID
    """)
    rows = cur.fetchall()
    cur.close()
    return rows or []

def get_ingredient(conn, ingredient_id: int):
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT IngredientID, Name, Unit, Calories, QuantityAvailable
        FROM ingredient
        WHERE IngredientID = %s
    """, (ingredient_id,))
    row = cur.fetchone()
    cur.close()
    return row

# Add new ingredient
def add_ingredient(conn, name, unit, calories, qty_available):
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO ingredient (Name, Unit, Calories, QuantityAvailable)
            VALUES (%s, %s, %s, %s)
        """, (name, unit, calories, qty_available))
        conn.commit()
    except Error as e:
        conn.rollback()
        raise e
    finally:
        cur.close()

# Edit existing ingredient
def update_ingredient(conn, iid, name, unit, calories, qty_available):
    cur = conn.cursor()
    try:
        cur.execute("""
            UPDATE ingredient
            SET Name=%s, Unit=%s, Calories=%s, QuantityAvailable=%s
            WHERE IngredientID=%s
        """, (name, unit, calories, qty_available, iid))
        conn.commit()
    except Error as e:
        conn.rollback()
        raise e
    finally:
        cur.close()

# Delete ingredient
def delete_ingredient(conn, iid):
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM ingredient WHERE IngredientID=%s", (iid,))
        conn.commit()
    except Error as e:
        conn.rollback()
        raise e
    finally:
        cur.close()


# -------- RECIPES --------
def list_recipes(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT RecipeID, Name, CookingTime, Servings, Category, UserID
        FROM recipe
        ORDER BY RecipeID
    """)
    rows = cur.fetchall()
    cur.close()
    return rows or []

def get_recipe_ingredients(conn, recipe_id: int):
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT ri.IngredientID, i.Name, i.Unit, ri.Quantity
        FROM recipe_ingredient ri
        JOIN ingredient i ON ri.IngredientID = i.IngredientID
        WHERE ri.RecipeID = %s
    """, (recipe_id,))
    rows = cur.fetchall()
    cur.close()
    return rows or []


# -------- SHOPPING LISTS --------
def create_shoppinglist(conn, user_id: int, items: list[dict]):
    """
    items = [{IngredientID:int, Quantity:float, Price:float}, ...]
    returns ListID
    """
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO shoppinglist (UserID, DateCreated, TotalCost)
            VALUES (%s, CURDATE(), %s)
        """, (user_id, 0.0))
        lid = cur.lastrowid

        for it in items:
            cur.execute("""
                INSERT INTO listitems (ListID, IngredientID, Quantity, Price)
                VALUES (%s, %s, %s, %s)
            """, (lid, it["IngredientID"], it["Quantity"], it.get("Price", 0.0)))
            cur.execute("""
                UPDATE ingredient
                SET QuantityAvailable = QuantityAvailable - %s
                WHERE IngredientID = %s
            """, (it["Quantity"], it["IngredientID"]))
        conn.commit()
        return lid
    except Error:
        conn.rollback()
        raise
    finally:
        cur.close()

def list_shoppinglists(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT ListID, UserID, DateCreated, TotalCost
        FROM shoppinglist
        ORDER BY ListID DESC
    """)
    rows = cur.fetchall()
    cur.close()
    return rows or []

def get_listitems(conn, list_id: int):
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT li.ListItemsID, li.IngredientID, i.Name, li.Quantity, li.Price
        FROM listitems li
        JOIN ingredient i ON li.IngredientID = i.IngredientID
        WHERE li.ListID = %s
        ORDER BY li.ListItemsID
    """, (list_id,))
    rows = cur.fetchall()
    cur.close()
    return rows or []


# -------- MEAL PLANS --------
def list_mealplans(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT PlanID, UserID, StartDate, EndDate
        FROM mealplan
        ORDER BY PlanID DESC
    """)
    rows = cur.fetchall()
    cur.close()
    return rows or []

def create_mealplan(conn, user_id: int, start_date: str, end_date: str):
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO mealplan (UserID, StartDate, EndDate)
            VALUES (%s, %s, %s)
        """, (user_id, start_date, end_date))
        pid = cur.lastrowid
        conn.commit()
        return pid
    except Error:
        conn.rollback()
        raise
    finally:
        cur.close()

def add_recipe_to_mealplan(conn, plan_id: int, recipe_id: int):
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO mealplan_recipe (PlanID, RecipeID)
            VALUES (%s, %s)
        """, (plan_id, recipe_id))
        conn.commit()
    except Error:
        conn.rollback()
        raise
    finally:
        cur.close()

def get_mealplan_recipes(conn, plan_id: int):
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT r.RecipeID, r.Name, r.CookingTime, r.Servings, r.Category
        FROM mealplan_recipe mr
        JOIN recipe r ON mr.RecipeID = r.RecipeID
        WHERE mr.PlanID = %s
        ORDER BY r.RecipeID
    """, (plan_id,))
    rows = cur.fetchall()
    cur.close()
    return rows or []
