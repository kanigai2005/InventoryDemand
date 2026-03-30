#!/usr/bin/env python3
"""
Database Manager Module
Handles:
- User authentication and role management
- Product registry and metadata
- Audit logging
- Session tracking
"""

import sqlite3
import hashlib
import json
from datetime import datetime

# ========== CORE SECURITY ==========
def hash_pass(password):
    """Secure password hashing using SHA-256"""
    return hashlib.sha256(str.encode(password)).hexdigest()

# ========== DATABASE INITIALIZATION ==========
def init_db():
    """Initialize user authentication database"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (username TEXT PRIMARY KEY, 
                  password TEXT, 
                  role TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  last_login TIMESTAMP)''')
    
    # Create default Super Admin
    admin_pass = hash_pass("admin123")
    c.execute("INSERT OR IGNORE INTO users VALUES (?, ?, ?, ?, ?)", 
             ("admin", admin_pass, "Admin", datetime.now(), None))
    
    conn.commit()
    conn.close()

def init_product_db():
    """Initialize product registry database"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    # Product Registry Table
    c.execute('''CREATE TABLE IF NOT EXISTS product_registry 
                 (product_id TEXT PRIMARY KEY, 
                  original_name TEXT, 
                  category TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Audit Log Table
    c.execute('''CREATE TABLE IF NOT EXISTS audit_log 
                 (log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT,
                  action TEXT,
                  product_id TEXT,
                  details TEXT,
                  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Bundle Performance Table (Novelty Tracking)
    c.execute('''CREATE TABLE IF NOT EXISTS bundle_performance 
                 (bundle_id INTEGER PRIMARY KEY AUTOINCREMENT,
                  product_1 TEXT,
                  product_2 TEXT,
                  discount_percent REAL,
                  units_sold INTEGER DEFAULT 0,
                  revenue_generated REAL DEFAULT 0,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  updated_at TIMESTAMP)''')
    
    # Dynamic Price Log
    c.execute('''CREATE TABLE IF NOT EXISTS price_history 
                 (price_id INTEGER PRIMARY KEY AUTOINCREMENT,
                  product_id TEXT,
                  base_price REAL,
                  recommended_price REAL,
                  actual_price REAL,
                  reason TEXT,
                  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    conn.commit()
    conn.close()

# ========== PRODUCT MANAGEMENT ==========
def register_product(p_id, name, category):
    """Register a new product in the registry"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("INSERT INTO product_registry (product_id, original_name, category) VALUES (?, ?, ?)", 
                 (p_id, name, category))
        
        # Log the action
        log_action("system", "PRODUCT_REGISTERED", p_id, f"New product: {name}")
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error registering product: {e}")
        return False
    finally:
        conn.close()

def get_product_name(p_id):
    """Retrieve product name from registry"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT original_name FROM product_registry WHERE product_id=?", (p_id,))
        res = c.fetchone()
        conn.close()
        return res[0] if res else f"Unknown ({p_id})"
    except:
        return f"Unknown ({p_id})"

def get_product_category(p_id):
    """Retrieve product category"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT category FROM product_registry WHERE product_id=?", (p_id,))
        res = c.fetchone()
        conn.close()
        return res[0] if res else "Uncategorized"
    except:
        return "Uncategorized"

def seed_registry_from_csv(df):
    """Populate product registry from CSV data efficiently"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Get existing product IDs in one go
        c.execute("SELECT product_id FROM product_registry")
        existing_ids = {row[0] for row in c.fetchall()}
        
        # Get unique products from CSV
        cols = ['Product ID', 'Category']
        if 'Product Name' in df.columns:
            cols.append('Product Name')
        unique_prods = df[cols].drop_duplicates('Product ID')
        
        to_insert = []
        to_update = []
        for _, row in unique_prods.iterrows():
            p_id = row['Product ID']
            category = row.get('Category', 'Unknown')
            # Use Product Name column if available, else fallback
            if 'Product Name' in row and str(row['Product Name']).strip() and row['Product Name'] != p_id:
                name = str(row['Product Name']).strip()
            else:
                name = f"Product {p_id}"
            if p_id not in existing_ids:
                to_insert.append((p_id, name, category))
            else:
                # Update name if it was still the generic fallback
                to_update.append((name, p_id))
        
        if to_insert:
            c.executemany(
                "INSERT INTO product_registry (product_id, original_name, category) VALUES (?, ?, ?)",
                to_insert
            )
        if to_update:
            c.executemany(
                "UPDATE product_registry SET original_name=? WHERE product_id=? AND original_name LIKE 'Product P%'",
                to_update
            )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error seeding product registry: {e}")

# ========== USER MANAGEMENT ==========
def add_user(username, password, role):
    """Add a new user to the system"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password, role, created_at) VALUES (?, ?, ?, ?)", 
                 (username, hash_pass(password), role, datetime.now()))
        
        log_action("admin", "USER_CREATED", username, f"Role: {role}")
        
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    except Exception as e:
        print(f"Error adding user: {e}")
        return False
    finally:
        conn.close()

def check_user(username, password):
    """Verify user credentials and return role"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT role FROM users WHERE username=? AND password=?", 
                 (username, hash_pass(password)))
        result = c.fetchone()
        
        if result:
            # Update last login
            c.execute("UPDATE users SET last_login=? WHERE username=?", 
                     (datetime.now(), username))
            conn.commit()
            
            log_action(username, "LOGIN", username, "User logged in")
        
        conn.close()
        return result[0] if result else None
    except Exception as e:
        print(f"Error checking user: {e}")
        return None

def get_all_users():
    """Retrieve all users (Admin only)"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT username, role, created_at, last_login FROM users")
        users = c.fetchall()
        conn.close()
        return users
    except:
        return []

def delete_user(username):
    """Remove a user from the system"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("DELETE FROM users WHERE username=?", (username,))
        conn.commit()
        
        log_action("admin", "USER_DELETED", username, "User removed")
        
        return True
    except:
        return False
    finally:
        conn.close()

# ========== AUDIT LOGGING ==========
def log_action(username, action, resource_id, details):
    """Log user actions for audit trail"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("INSERT INTO audit_log (username, action, product_id, details, timestamp) VALUES (?, ?, ?, ?, ?)",
                 (username, action, resource_id, details, datetime.now()))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error logging action: {e}")

def get_audit_log(limit=100):
    """Retrieve audit log entries"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("""SELECT username, action, product_id, details, timestamp 
                    FROM audit_log 
                    ORDER BY timestamp DESC 
                    LIMIT ?""", (limit,))
        logs = c.fetchall()
        conn.close()
        return logs
    except:
        return []

# ========== BUNDLE PERFORMANCE TRACKING ==========
def log_bundle_sale(product_1, product_2, discount_percent, units_sold, revenue):
    """Track bundle performance for optimization"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("""INSERT INTO bundle_performance 
                    (product_1, product_2, discount_percent, units_sold, revenue_generated, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                 (product_1, product_2, discount_percent, units_sold, revenue, datetime.now(), datetime.now()))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error logging bundle: {e}")
        return False

def get_bundle_performance():
    """Retrieve bundle performance metrics"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("""SELECT product_1, product_2, discount_percent, SUM(units_sold), SUM(revenue_generated)
                    FROM bundle_performance
                    GROUP BY product_1, product_2
                    ORDER BY SUM(revenue_generated) DESC""")
        results = c.fetchall()
        conn.close()
        return results
    except:
        return []

# ========== DYNAMIC PRICING HISTORY ==========
def log_price_change(product_id, base_price, recommended_price, actual_price, reason):
    """Track pricing decisions and outcomes"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("""INSERT INTO price_history 
                    (product_id, base_price, recommended_price, actual_price, reason, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                 (product_id, base_price, recommended_price, actual_price, reason, datetime.now()))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error logging price change: {e}")
        return False

def get_price_history(product_id=None, limit=50):
    """Retrieve pricing history"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        if product_id:
            c.execute("""SELECT product_id, base_price, recommended_price, actual_price, reason, timestamp
                        FROM price_history
                        WHERE product_id=?
                        ORDER BY timestamp DESC
                        LIMIT ?""", (product_id, limit))
        else:
            c.execute("""SELECT product_id, base_price, recommended_price, actual_price, reason, timestamp
                        FROM price_history
                        ORDER BY timestamp DESC
                        LIMIT ?""", (limit,))
        
        results = c.fetchall()
        conn.close()
        return results
    except:
        return []

# ========== ANALYTICS & INSIGHTS ==========
def get_system_analytics():
    """Generate system-wide analytics"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Total users
        c.execute("SELECT COUNT(*) FROM users")
        total_users = c.fetchone()[0]
        
        # Total products
        c.execute("SELECT COUNT(*) FROM product_registry")
        total_products = c.fetchone()[0]
        
        # Recent activity
        c.execute("SELECT COUNT(*) FROM audit_log WHERE DATE(timestamp) = DATE('now')")
        today_actions = c.fetchone()[0]
        
        # Top bundles
        c.execute("""SELECT product_1, product_2, SUM(units_sold) as total_sold
                    FROM bundle_performance
                    GROUP BY product_1, product_2
                    ORDER BY total_sold DESC
                    LIMIT 5""")
        top_bundles = c.fetchall()
        
        conn.close()
        
        return {
            'total_users': total_users,
            'total_products': total_products,
            'today_actions': today_actions,
            'top_bundles': top_bundles
        }
    except Exception as e:
        print(f"Error getting analytics: {e}")
        return {}
