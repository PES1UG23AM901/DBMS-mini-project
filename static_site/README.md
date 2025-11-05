Static demo site for your `recipe_manager` database

Files
- index.html — landing page and explanation
- catalog.html — combined Ingredients and Recipes view, add to cart UI
- cart.html — view cart and checkout (simulated)
- data.js — embedded sample data (extracted from your SQL dump) and localStorage helpers
- styles.css — minimal styling

How to use
1. Open `index.html` in your browser (double-click or use file:// path).
2. Browse Catalog, add ingredients (or recipe ingredients) to the cart.
3. Go to Cart and press Checkout — this will create a shopping list and update the demo inventory in your browser's localStorage.

Notes
- This is intentionally static and runs purely in the browser. It does not connect to a real MySQL server. It's useful to demo flows quickly.
- If you want the same UI bound to your real MySQL DB, I can convert this into a small server (Flask or Node) and wire it to your `recipe_manager` DB.
