let's flesh out this idea a bit more. I can see a "set optimal price" button when a seller is adding a new item. when this button is pressed, it calculates the price based on already existing items in the inventory. and let's go column by column to see how it would work for the object Item{
  id,
  cost,
  currentPrice,
  stock,
  category,
  lastWeekSale
}

1. current price -> user set price
2. cost -> user set cost
3. stock -> stock
4. sold -> sold
5. competitor price -> dependant on existing inventory items
6. category -> array of categories
7. cart_categories -> user cart items categories
8. season_demand_factor -> user set
9. shipping_delay -> user set delay

now let's come back to existing inventory items and how it helps us. for example here's an item object:

toothPaste{
  2345,
  12.99,
  15.99,
  124,
  ["hygiene", "personal care"],
  47  
}

we can have a derived table which will reverse index categories, for above example it will be like:
================Categories================
id, description, itemids, average cost, average price, average profit
33, "hygiene", Set(2345), 12.99, 15.99, 3.00
41, "personal care", Set(2345), 12.99, 15.99, 3.00
================Categories================
then we can use this derived table to get average prices on a category and use it to calculate competitor price