import os
import psycopg2
import bcrypt  
from dotenv import load_dotenv
from pathlib import Path

# 1. Find and load .env from the same folder
env_path = Path(__file__).resolve().parents[2] / '.env'
load_dotenv(dotenv_path=env_path)

DATABASE_URL = os.getenv("DATABASE_URL")

def seed_users():
    if not DATABASE_URL:
        print(f"❌ Error: DATABASE_URL not found at {env_path}")
        return

    print("Connecting to Supabase...")

    try:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()

        # 2. Securely hash passwords directly with bcrypt
        # We encode strings to bytes before hashing
        admin_raw = "admin_secure_123".encode('utf-8')
        customer_raw = "customer_pass_456".encode('utf-8')
        
        admin_hash = bcrypt.hashpw(admin_raw, bcrypt.gensalt()).decode('utf-8')
        customer_hash = bcrypt.hashpw(customer_raw, bcrypt.gensalt()).decode('utf-8')

        print("Updating roles...")
        cur.execute("INSERT INTO roles (name) VALUES ('admin'), ('customer') ON CONFLICT (name) DO NOTHING")
        
        cur.execute("SELECT id, name FROM roles")
        roles = {name: id for id, name in cur.fetchall()}

        print("Seeding users into cloud database...")
        
        # Insert Admin
        cur.execute("""
            INSERT INTO users (email, password_hash, role_id, first_name, last_name, is_active)
            VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (email) DO NOTHING
        """, ('admin@test.com', admin_hash, roles['admin'], 'System', 'Admin', True))

        # Insert Customer
        cur.execute("""
            INSERT INTO users (email, password_hash, role_id, first_name, last_name, is_active)
            VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (email) DO NOTHING
        """, ('customer@test.com', customer_hash, roles['customer'], 'John', 'Doe', True))

        conn.commit()
        print("✅ Success: Test accounts created in Supabase!")

    except Exception as e:
        print(f"❌ Database Error: {e}")
        if 'conn' in locals(): conn.rollback()
    finally:
        if 'cur' in locals(): cur.close()
        if 'conn' in locals(): conn.close()

if __name__ == "__main__":
    seed_users()