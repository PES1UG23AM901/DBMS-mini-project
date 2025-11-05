// Sample data extracted from your SQL dump. This static demo uses local data and localStorage only.
window.DB = {
  ingredients: [
    { IngredientID: 1, Name: "Tomato", Unit: "grams", Calories: 18, QuantityAvailable: 50.00 },
    { IngredientID: 2, Name: "Onion", Unit: "grams", Calories: 40, QuantityAvailable: 300.00 },
    { IngredientID: 3, Name: "Rice", Unit: "grams", Calories: 130, QuantityAvailable: 1000.00 }
  ],
  recipes: [
    { RecipeID: 1, Name: "Tomato Rice", CookingTime: 30, Servings: 2, Category: "Lunch", UserID: 1,
      ingredients: [ { IngredientID:1, Quantity:100.00 }, { IngredientID:2, Quantity:50.00 }, { IngredientID:3, Quantity:200.00 } ] },
    { RecipeID: 2, Name: "Paneer Butter Masala", CookingTime:45, Servings:4, Category: "Dinner", UserID:2, ingredients: [] },
    { RecipeID: 3, Name: "Paneer Butter Masala", CookingTime:45, Servings:4, Category: "Dinner", UserID:2, ingredients: [] }
  ],
  users: [ { UserID:1, Name:"Vivian" }, { UserID:2, Name:"Viraj" } ],
  shoppinglists: [ { ListID: 1, UserID:1, DateCreated: '2025-10-16', TotalCost: 0.00, items: [] } ]
};

// helpers for demo-local storage
(function(){
  const key = 'recipe_demo_db';
  function load(){
    try{ const v = localStorage.getItem(key); return v ? JSON.parse(v) : window.DB; }catch(e){return window.DB}
  }
  function save(data){ localStorage.setItem(key, JSON.stringify(data)); }
  // Expose simple API
  window.DemoDB = {
    load, save,
    reset(){ localStorage.removeItem(key); return load(); }
  };
})();
