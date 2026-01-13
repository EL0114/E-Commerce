import os
import psycopg2
from dotenv import load_dotenv
from pathlib import Path
import random
import uuid

# Load .env from repo root
env_path = Path(__file__).resolve().parents[2] / '.env'
load_dotenv(dotenv_path=env_path)

DATABASE_URL = os.getenv("DATABASE_URL")

def generate_products(num_products=5000):
    categories = [
        ('Electronics', 'electronics', 'Gadgets, computers, tech devices'),
        ('Clothing', 'clothing', 'Apparel, shoes, accessories'),
        ('Home & Kitchen', 'home-kitchen', 'Furniture, kitchen, home goods'),
        ('Books & Media', 'books-media', 'Books, magazines, digital media'),
        ('Sports', 'sports', 'Sports gear, equipment, apparel'),
        ('Toys & Games', 'toys-games', 'Toys, board games, and puzzles')
    ]

    products = []
    for _ in range(num_products):
        category = random.choice(categories)
        cat_name, slug_category, _ = category

        # Generate unique identifiers
        product_uuid = str(uuid.uuid4())[:8]
        product_sku = str(uuid.uuid4())[:12]  # SKU must be unique and NOT NULL
        product_name = f"{cat_name} Product {product_uuid}"
        product_slug = f"{slug_category}-product-{product_uuid}"
        description = f"A high-quality {cat_name.lower()} product."

        price = round(random.uniform(5, 1500), 2)
        stock_quantity = random.randint(10, 200)

        products.append((product_sku, product_name, product_slug, description, price, stock_quantity, cat_name, True))

    return categories, products

def seed_inventory(num_products=5000):
    if not DATABASE_URL:
        print(f"❌ Error: DATABASE_URL not found at {env_path}")
        return

    print(f"Connecting to Supabase to seed {num_products} products...")

    try:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()

        # Insert categories first
        categories, products = generate_products(num_products)
        cur.executemany(
            "INSERT INTO categories (name, slug, description) VALUES (%s, %s, %s) ON CONFLICT (name) DO NOTHING",
            categories
        )

        # Fetch category IDs
        cur.execute("SELECT id, name FROM categories")
        cat_map = {name: id for id, name in cur.fetchall()}

        # Replace category name with category_id
        products_prepared = []
        for p in products:
            sku, name, slug, desc, price, qty, cat_name, active = p
            products_prepared.append((sku, name, slug, desc, price, qty, cat_map[cat_name], active))

        # Insert products in batches
        batch_size = 500
        for i in range(0, len(products_prepared), batch_size):
            batch = products_prepared[i:i+batch_size]
            cur.executemany("""
                INSERT INTO products (sku, name, slug, description, price, stock_quantity, category_id, is_active)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (slug) DO NOTHING
            """, batch)
            print(f"Inserted batch {i//batch_size + 1}")

        conn.commit()
        print(f"✅ Success: Seeded {num_products} products in Supabase!")

    except Exception as e:
        print(f"❌ Database Error: {e}")
        if 'conn' in locals(): conn.rollback()
    finally:
        if 'cur' in locals(): cur.close()
        if 'conn' in locals(): conn.close()

if __name__ == "__main__":
    # Change this number to seed more or fewer products
    seed_inventory(num_products=5000)
