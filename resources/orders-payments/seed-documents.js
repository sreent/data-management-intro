// ============================================================
// Orders & Payments — the shop as MongoDB documents
// MongoDB 4.4+
// ============================================================
// The rows of seed-data.sql, as documents, small enough to trace by hand.
// 5 customers | 6 products | 7 orders, with 13 lines and 6 payments
//
// Each order keeps its lines, and its payment once it has one, inside it.
// Every _id is the row's id in seed-data.sql: customer_id, product_id or order_id.
// A line keeps a copy of its product's name beside the product_id.
// Prices and totals are plain numbers, as written in seed-data.sql.
// Dates are text in year-month-day order.
// Not here: postcodes' cities, sales reps, shipments, reviews, categories,
// suppliers, offices and employees.
// ============================================================

// ── Customers (Eve has no postcode and no orders) ──
db.customers.insertMany([
    {"_id": 1, "name": "Alice Tan", "email": "alice@example.com", "postcode": "018956"},
    {"_id": 2, "name": "Bob Patel", "email": "bob@example.com", "postcode": "50088"},
    {"_id": 3, "name": "Carol Lim", "email": "carol@example.com", "postcode": "10110"},
    {"_id": 4, "name": "Dave Wong", "email": "dave@example.com", "postcode": "018956"},
    {"_id": 5, "name": "Eve Santos", "email": "eve@example.com"}
]);

// ── Products (Screen 24" has never been ordered) ──
db.products.insertMany([
    {"_id": 1, "name": "Widget A", "price": 9.99, "quantity_in_stock": 500},
    {"_id": 2, "name": "Widget B", "price": 14.99, "quantity_in_stock": 300},
    {"_id": 3, "name": "Gadget X", "price": 49.99, "quantity_in_stock": 100},
    {"_id": 4, "name": "Gadget Y", "price": 79.99, "quantity_in_stock": 80},
    {"_id": 5, "name": "Cable USB-C", "price": 4.99, "quantity_in_stock": 1000},
    {"_id": 6, "name": "Screen 24\"", "price": 199.99, "quantity_in_stock": 60}
]);

// ── Orders, each with its lines and its payment (pending order 106 has none) ──
db.orders.insertMany([
    {
        "_id": 101,
        "customer_id": 1,
        "invoice_number": "INV-2024-00101",
        "order_date": "2024-03-15",
        "status": "completed",
        "lines": [
            {"product_id": 1, "name": "Widget A", "quantity": 2, "unit_price": 9.99},
            {"product_id": 2, "name": "Widget B", "quantity": 1, "unit_price": 14.99}
        ],
        "order_total": 34.97,
        "payment": {"payment_id": 201, "amount": 34.97, "payment_date": "2024-03-15", "method": "card"}
    },
    {
        "_id": 102,
        "customer_id": 1,
        "invoice_number": "INV-2024-00102",
        "order_date": "2024-06-20",
        "status": "completed",
        "lines": [
            {"product_id": 3, "name": "Gadget X", "quantity": 1, "unit_price": 49.99}
        ],
        "order_total": 49.99,
        "payment": {"payment_id": 202, "amount": 49.99, "payment_date": "2024-06-20", "method": "paypal"}
    },
    {
        "_id": 103,
        "customer_id": 2,
        "invoice_number": "INV-2024-00103",
        "order_date": "2024-04-10",
        "status": "shipped",
        "lines": [
            {"product_id": 1, "name": "Widget A", "quantity": 1, "unit_price": 9.99},
            {"product_id": 2, "name": "Widget B", "quantity": 1, "unit_price": 14.99},
            {"product_id": 5, "name": "Cable USB-C", "quantity": 1, "unit_price": 4.99}
        ],
        "order_total": 29.97,
        "payment": {"payment_id": 203, "amount": 29.97, "payment_date": "2024-04-10", "method": "card"}
    },
    {
        "_id": 104,
        "customer_id": 2,
        "invoice_number": "INV-2024-00104",
        "order_date": "2024-09-01",
        "status": "paid",
        "lines": [
            {"product_id": 3, "name": "Gadget X", "quantity": 1, "unit_price": 49.99},
            {"product_id": 4, "name": "Gadget Y", "quantity": 1, "unit_price": 79.99}
        ],
        "order_total": 129.98,
        "payment": {"payment_id": 204, "amount": 129.98, "payment_date": "2024-09-01", "method": "bank_transfer"}
    },
    {
        "_id": 105,
        "customer_id": 3,
        "invoice_number": "INV-2024-00105",
        "order_date": "2024-07-22",
        "status": "completed",
        "lines": [
            {"product_id": 4, "name": "Gadget Y", "quantity": 1, "unit_price": 79.99}
        ],
        "order_total": 79.99,
        "payment": {"payment_id": 205, "amount": 79.99, "payment_date": "2024-07-22", "method": "card"}
    },
    {
        "_id": 106,
        "customer_id": 3,
        "invoice_number": "INV-2024-00106",
        "order_date": "2024-11-05",
        "status": "pending",
        "lines": [
            {"product_id": 1, "name": "Widget A", "quantity": 3, "unit_price": 9.99},
            {"product_id": 5, "name": "Cable USB-C", "quantity": 2, "unit_price": 4.99}
        ],
        "order_total": 39.95
    },
    {
        "_id": 107,
        "customer_id": 4,
        "invoice_number": "INV-2024-00107",
        "order_date": "2024-08-18",
        "status": "completed",
        "lines": [
            {"product_id": 2, "name": "Widget B", "quantity": 1, "unit_price": 14.99},
            {"product_id": 5, "name": "Cable USB-C", "quantity": 3, "unit_price": 4.99}
        ],
        "order_total": 29.96,
        "payment": {"payment_id": 206, "amount": 29.96, "payment_date": "2024-08-18", "method": "paypal"}
    }
]);
