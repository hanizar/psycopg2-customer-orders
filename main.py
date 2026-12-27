# main.py
from customer_orders import (
    get_all_customers,
    get_customer_by_email,
    add_customer,
    get_customer_orders,
    update_customer_city,
    delete_customer,
    get_top_customers,
    search_customers,
    get_customer_count,
    get_orders_by_date_range,
    get_product_sales,
    get_all_product_sales,
)

if __name__ == "__main__":
    print("=== All customers ===")
    for c in get_all_customers():
        print(c)

    print("\n=== Add customer ===")
    new_id = add_customer("Test User", "test@example.com", "Munich")
    print(f"Added customer with id: {new_id}")

    print("\n=== Find by email ===")
    print(get_customer_by_email("test@example.com"))

    print("\n=== Orders for customer ===")
    customers = get_all_customers()
    if customers:
        print(get_customer_orders(customers[0]["id"]))
    else:
        print("No customers found")

    print("\n=== Update city ===")
    print("Updated:", update_customer_city(new_id, "Hamburg"))

    print("\n=== Top customers ===")
    for c in get_top_customers(3):
        print(dict(c))

    print("\n=== Search: city=Berlin ===")
    for c in search_customers(city="Berlin"):
        print(c)

    print("\n=== Search: name=sara ===")
    for c in search_customers(name="sara"):
        print(c)

    print("\n=== Customer count ===")
    print(get_customer_count())

    print("\n=== Orders by date range ===")
    for o in get_orders_by_date_range("2024-03-21", "2024-09-21"):
        print(dict(o))

    print("\n=== Product sales ===")
    for p in get_product_sales():
        print(dict(p))

    print("\n=== All product sales (incl. zero) ===")
    for p in get_all_product_sales():
        print(dict(p))

    print("\n=== Delete customer ===")
    print("Deleted:", delete_customer(new_id))