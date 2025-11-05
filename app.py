"""Small Flask web app for demonstrating the recipe_manager DB."""
from flask import Flask, render_template, request, redirect, url_for, session, flash
import db as dbmod

app = Flask(__name__)
app.secret_key = "replace-with-a-secure-key"

# Default DB config - edit or read from env as needed
DB_CONFIG = {"host": "localhost", "user": "root", "password": "", "database": "recipe_manager", "port": 3306}


def get_conn():
    return dbmod.get_connection(DB_CONFIG)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/ingredients')
def ingredients():
    conn = get_conn()
    try:
        rows = dbmod.list_ingredients(conn)
        return render_template('ingredients.html', ingredients=rows)
    finally:
        conn.close()


@app.route('/cart')
def cart_view():
    cart = session.get('cart', {})
    # cart is {ingredient_id: quantity}
    items = []
    if cart:
        conn = get_conn()
        try:
            for iid, qty in cart.items():
                ing = dbmod.get_ingredient(conn, int(iid))
                if ing:
                    items.append({'IngredientID': iid, 'Name': ing['Name'], 'Quantity': qty, 'Unit': ing['Unit']})
        finally:
            conn.close()
    return render_template('cart.html', items=items)


@app.route('/cart/add', methods=['POST'])
def cart_add():
    iid = request.form.get('ingredient_id')
    qty = request.form.get('quantity', type=float)
    if not iid or qty is None:
        flash('Invalid add-to-cart')
        return redirect(url_for('ingredients'))
    cart = session.setdefault('cart', {})
    cart[iid] = cart.get(iid, 0) + qty
    session['cart'] = cart
    flash('Added to cart')
    return redirect(url_for('ingredients'))


@app.route('/cart/remove', methods=['POST'])
def cart_remove():
    iid = request.form.get('ingredient_id')
    if not iid:
        return redirect(url_for('cart_view'))
    cart = session.get('cart', {})
    cart.pop(iid, None)
    session['cart'] = cart
    return redirect(url_for('cart_view'))


@app.route('/checkout', methods=['POST'])
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash('Cart is empty')
        return redirect(url_for('cart_view'))
    # For demo, use UserID=1
    user_id = 1
    items = [{'IngredientID': int(iid), 'Quantity': float(qty), 'Price': 0.0} for iid, qty in cart.items()]
    conn = get_conn()
    try:
        lid = dbmod.create_shoppinglist(conn, user_id, items)
        flash(f'Checked out into shopping list {lid}')
        session['cart'] = {}
    except Exception as e:
        flash(f'Checkout error: {e}')
    finally:
        conn.close()
    return redirect(url_for('shoppinglists'))


@app.route('/recipes')
def recipes():
    conn = get_conn()
    try:
        rows = dbmod.list_recipes(conn)
        return render_template('recipes.html', recipes=rows)
    finally:
        conn.close()


@app.route('/recipes/<int:rid>')
def recipe_view(rid):
    conn = get_conn()
    try:
        ingredients = dbmod.get_recipe_ingredients(conn, rid)
        return render_template('recipe_view.html', ingredients=ingredients, recipe_id=rid)
    finally:
        conn.close()


@app.route('/recipes/<int:rid>/add_to_cart', methods=['POST'])
def recipe_add_to_cart(rid):
    conn = get_conn()
    try:
        ingredients = dbmod.get_recipe_ingredients(conn, rid)
        cart = session.setdefault('cart', {})
        for ing in ingredients:
            iid = str(ing['IngredientID'])
            cart[iid] = cart.get(iid, 0) + float(ing['Quantity'])
        session['cart'] = cart
        flash('Recipe ingredients added to cart')
    finally:
        conn.close()
    return redirect(url_for('recipes'))


@app.route('/shoppinglists')
def shoppinglists():
    conn = get_conn()
    try:
        lists = dbmod.list_shoppinglists(conn)
        # optionally fetch items per list
        for l in lists:
            l['items'] = dbmod.get_listitems(conn, l['ListID'])
        return render_template('shoppinglists.html', lists=lists)
    finally:
        conn.close()


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
