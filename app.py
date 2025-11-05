from flask import Flask, render_template, request, redirect, url_for, session, flash
import db
from datetime import date

app = Flask(__name__)
app.secret_key = "replace-with-a-secure-random-key"

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Viv_15_ian",        # put your MySQL password here
    "database": "recipe_manager",
    "port": 3306,
}

def get_conn():
    return db.get_connection(DB_CONFIG)


# ---------------- HOME ----------------
@app.route("/")
def index():
    return render_template("index.html")


# ---------------- INGREDIENTS ----------------
@app.route("/ingredients")
def ingredients():
    search = request.args.get("search", "")
    sort = request.args.get("sort", "IngredientID")

    conn = get_conn()
    try:
        rows = db.list_ingredients(conn)
        # Filter search
        if search:
            rows = [r for r in rows if search.lower() in r["Name"].lower()]
        # Sort
        rows.sort(key=lambda x: x.get(sort) or 0)
        return render_template("ingredients.html", ingredients=rows, search=search, sort=sort)
    finally:
        conn.close()


@app.route("/ingredients/add", methods=["POST"])
def add_ingredient():
    name = request.form.get("name")
    unit = request.form.get("unit")
    calories = request.form.get("calories", type=int)
    qty = request.form.get("quantity", type=int)  # integers only

    if not name or not unit or calories is None or qty is None:
        flash("Please fill all fields correctly.", "danger")
        return redirect(url_for("ingredients"))

    conn = get_conn()
    try:
        db.add_ingredient(conn, name, unit, calories, qty)
        flash(f"Ingredient '{name}' added successfully!", "success")
    except Exception as e:
        flash(f"Error adding ingredient: {e}", "danger")
    finally:
        conn.close()

    return redirect(url_for("ingredients"))


@app.route("/ingredients/edit/<int:iid>", methods=["POST"])
def edit_ingredient(iid):
    name = request.form.get("name")
    unit = request.form.get("unit")
    calories = request.form.get("calories", type=int)
    qty = request.form.get("quantity", type=int)

    conn = get_conn()
    try:
        db.update_ingredient(conn, iid, name, unit, calories, qty)
        flash("Ingredient updated successfully!", "success")
    except Exception as e:
        flash(f"Error updating ingredient: {e}", "danger")
    finally:
        conn.close()

    return redirect(url_for("ingredients"))


@app.route("/ingredients/delete/<int:iid>", methods=["POST"])
def delete_ingredient(iid):
    conn = get_conn()
    try:
        db.delete_ingredient(conn, iid)
        flash("Ingredient deleted successfully.", "info")
    except Exception as e:
        flash(f"Error deleting ingredient: {e}", "danger")
    finally:
        conn.close()

    return redirect(url_for("ingredients"))


# ---------------- CART ----------------
@app.route("/cart/add", methods=["POST"])
def cart_add():
    iid = request.form.get("ingredient_id", type=int)
    qty = request.form.get("quantity", type=int)  # integers only
    if not iid or qty is None or qty <= 0:
        flash("Invalid quantity.", "danger")
        return redirect(url_for("ingredients"))
    cart = session.setdefault("cart", {})
    cart[str(iid)] = cart.get(str(iid), 0) + qty
    session["cart"] = cart
    flash("Added to cart.", "success")
    return redirect(url_for("ingredients"))

@app.route('/cart/clear', methods=['POST'])
def cart_clear():
    """Clears all items from the shopping cart session."""
    session['cart'] = {}
    flash('Cart cleared successfully!', 'success')
    return redirect(url_for('cart_view'))



@app.route("/cart")
def cart_view():
    cart = session.get("cart", {})
    items = []
    if cart:
        conn = get_conn()
        try:
            for iid, qty in cart.items():
                ing = db.get_ingredient(conn, int(iid))
                if ing:
                    items.append({
                        "IngredientID": int(iid),
                        "Name": ing["Name"],
                        "Quantity": qty,
                        "Unit": ing["Unit"],
                    })
        finally:
            conn.close()
    return render_template("cart.html", items=items)


@app.route("/cart/remove", methods=["POST"])
def cart_remove():
    iid = request.form.get("ingredient_id")
    cart = session.get("cart", {})
    if iid in cart:
        cart.pop(iid)
        session["cart"] = cart
        flash("Removed.", "info")
    return redirect(url_for("cart_view"))


# ---------------- SHOPPING LISTS ----------------
@app.route("/checkout", methods=["POST"])
def checkout():
    cart = session.get("cart", {})
    if not cart:
        flash("Cart is empty.", "warning")
        return redirect(url_for("cart_view"))

    user_id = 1  # demo user
    items = [{"IngredientID": int(i), "Quantity": int(q), "Price": 0.0} for i, q in cart.items()]
    conn = get_conn()
    try:
        lid = db.create_shoppinglist(conn, user_id, items)
        session["cart"] = {}
        flash(f"Checked out to shopping list #{lid}.", "success")
        return redirect(url_for("shoppinglists"))
    except Exception as e:
        flash(f"Checkout failed: {e}", "danger")
        return redirect(url_for("cart_view"))
    finally:
        conn.close()


@app.route("/shoppinglists")
def shoppinglists():
    conn = get_conn()
    try:
        lists = db.list_shoppinglists(conn)
        for l in lists:
            l["list_items"] = db.get_listitems(conn, l["ListID"]) or []
        return render_template("shoppinglists.html", lists=lists)
    finally:
        conn.close()

@app.route('/shoppinglists/delete/<int:list_id>', methods=['POST'])
def delete_shoppinglist(list_id):
    conn = get_conn()
    try:
        cur = conn.cursor()
        # delete related list items first due to FK constraints
        cur.execute("DELETE FROM listitems WHERE ListID = %s", (list_id,))
        cur.execute("DELETE FROM shoppinglist WHERE ListID = %s", (list_id,))
        conn.commit()
        flash(f"Shopping List #{list_id} deleted successfully.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error deleting shopping list: {e}", "danger")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for('shoppinglists'))



# ---------------- RECIPES ----------------
@app.route("/recipes")
def recipes():
    conn = get_conn()
    try:
        rows = db.list_recipes(conn)
        return render_template("recipes.html", recipes=rows)
    finally:
        conn.close()


@app.route("/recipes/<int:rid>")
def recipe_view(rid):
    conn = get_conn()
    try:
        ingredients = db.get_recipe_ingredients(conn, rid)
        plans = db.list_mealplans(conn)
        return render_template("recipe_view.html", ingredients=ingredients, recipe_id=rid, plans=plans)
    finally:
        conn.close()


@app.route("/recipes/<int:rid>/add_to_cart", methods=["POST"])
def recipe_add_to_cart(rid):
    conn = get_conn()
    try:
        ingredients = db.get_recipe_ingredients(conn, rid)
        cart = session.setdefault("cart", {})
        for ing in ingredients:
            key = str(ing["IngredientID"])
            cart[key] = cart.get(key, 0) + int(ing["Quantity"])
        session["cart"] = cart
        flash("Recipe ingredients added to cart.", "success")
    finally:
        conn.close()
    return redirect(url_for("recipes"))


# ---------------- MEAL PLANS ----------------
@app.route("/mealplans")
def mealplans():
    conn = get_conn()
    try:
        plans = db.list_mealplans(conn)
        for p in plans:
            p["recipes"] = db.get_mealplan_recipes(conn, p["PlanID"]) or []
        return render_template("mealplans.html", plans=plans)
    finally:
        conn.close()

@app.route('/mealplans/update/<int:plan_id>', methods=['POST'])
def update_mealplan(plan_id):
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE mealplan SET StartDate = %s, EndDate = %s WHERE PlanID = %s", 
                    (start_date, end_date, plan_id))
        conn.commit()
        flash(f'Meal Plan #{plan_id} updated successfully!', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error updating meal plan: {e}', 'danger')
    finally:
        cur.close()
        conn.close()
    return redirect(url_for('mealplans'))

@app.route('/mealplans/delete/<int:plan_id>', methods=['POST'])
def delete_mealplan(plan_id):
    conn = get_conn()
    try:
        cur = conn.cursor()
        # delete linked recipes first to satisfy FK constraints
        cur.execute("DELETE FROM mealplan_recipe WHERE PlanID = %s", (plan_id,))
        cur.execute("DELETE FROM mealplan WHERE PlanID = %s", (plan_id,))
        conn.commit()
        flash(f"Meal Plan #{plan_id} deleted successfully.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error deleting meal plan: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for('mealplans'))


@app.route("/mealplans/new", methods=["POST"])
def mealplan_new():
    user_id = 1
    start = request.form.get("start_date") or date.today().isoformat()
    end = request.form.get("end_date") or date.today().isoformat()
    conn = get_conn()
    try:
        pid = db.create_mealplan(conn, user_id, start, end)
        flash(f"Meal plan #{pid} created.", "success")
    finally:
        conn.close()
    return redirect(url_for("mealplans"))


@app.route("/mealplans/<int:pid>/add_recipe", methods=["POST"])
def mealplan_add_recipe(pid):
    rid = request.form.get("recipe_id", type=int)
    if not rid:
        flash("Choose a recipe.", "warning")
        return redirect(url_for("mealplans"))
    conn = get_conn()
    try:
        db.add_recipe_to_mealplan(conn, pid, rid)
        flash("Recipe added to plan.", "success")
    except Exception as e:
        flash(f"Failed to add: {e}", "danger")
    finally:
        conn.close()
    return redirect(url_for("mealplans"))


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
