from .database import Database
import logging
from datetime import datetime

class DatabaseOps(Database):
    """Extended database operations for inventory management"""
    
    def __init__(self, *args, **kwargs):
        """Initialize and create necessary tables"""
        super().__init__(*args, **kwargs)
        self._create_users_table()
        self._create_purchase_history_table()
    
    def _create_users_table(self):
        """Create users table if it doesn't exist"""
        try:
            cursor = self.get_cursor()
            query = """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) UNIQUE NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    phone VARCHAR(20),
                    address TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_purchase_date TIMESTAMP NULL,
                    total_purchases INT DEFAULT 0,
                    total_amount_spent DECIMAL(10, 2) DEFAULT 0.00,
                    status ENUM('active', 'inactive', 'blocked') DEFAULT 'active'
                )
            """
            cursor.execute(query)
            self.connection.commit()
            logging.info("Users table created/verified")
        except Exception as e:
            logging.error(f"Error creating users table: {e}")
    
    def _create_purchase_history_table(self):
        """Create purchase history table if it doesn't exist"""
        try:
            cursor = self.get_cursor()
            query = """
                CREATE TABLE IF NOT EXISTS purchase_history (
                    purchase_id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    sku VARCHAR(255) NOT NULL,
                    product_title VARCHAR(255),
                    store_id INT NOT NULL,
                    quantity INT NOT NULL,
                    unit_price DECIMAL(10, 2) NOT NULL,
                    discount_applied DECIMAL(5, 2) DEFAULT 0.00,
                    total_price DECIMAL(10, 2) NOT NULL,
                    purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    payment_method VARCHAR(50),
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
                    INDEX idx_user_purchases (user_id, purchase_date),
                    INDEX idx_sku (sku),
                    INDEX idx_store (store_id)
                )
            """
            cursor.execute(query)
            self.connection.commit()
            logging.info("Purchase history table created/verified")
        except Exception as e:
            logging.error(f"Error creating purchase history table: {e}")
    
    def new_store(self, store_type: str, title: str, address: str):
        """
        Create a new inventory source (warehouse, store, or mobile cart)
        
        Args:
            store_type: Type of store ('warehouse', 'store', 'mobile_cart')
            title: Name/title of the store
            address: Physical address
        """
        try: 
            query = "INSERT INTO ids (type, title, address, status) VALUES (%s, %s, %s, 'active')"
            cursor = self.get_cursor()
            cursor.execute(query, (store_type, title, address))
            self.connection.commit()
            store_id = cursor.lastrowid
            
            # Create inventory table for this store
            create_table_query = f"""
                CREATE TABLE IF NOT EXISTS store_{store_id} (
                    sku VARCHAR(255) PRIMARY KEY,
                    product_title VARCHAR(255),
                    product_image_url TEXT,
                    product_description TEXT,
                    rate DECIMAL(10, 2) DEFAULT 0.00,
                    discount DECIMAL(5, 2) DEFAULT 0.00,
                    quantity INT DEFAULT 0,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (sku) REFERENCES products(sku) ON DELETE CASCADE
                )
            """
            cursor.execute(create_table_query)
            self.connection.commit()
            
            logging.info(f"Created new store: {store_type} - {title} (ID: {store_id})")
            return store_id
        except Exception as e:
            logging.error(f"Error creating store: {e}")
            return None

    def add_inventory(self, store_id: int, sku: str, product_title: str, product_image_url: str, 
                     description: str, rate: float, discount: float, quantity: int):
        """Add or update inventory in a specific store"""
        try:
            cursor = self.get_cursor()
            query = f"""
                INSERT INTO store_{store_id} (sku, product_title, product_image_url, product_description, rate, discount, quantity)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    quantity = %s,
                    product_title = %s,
                    product_image_url = %s,
                    product_description = %s,
                    rate = %s,
                    discount = %s
            """
            cursor.execute(query, (sku, product_title, product_image_url, description, rate, discount, quantity, 
                                  quantity, product_title, product_image_url, description, rate, discount))
            self.connection.commit()
            return True
        except Exception as e:
            logging.error(f"Error adding inventory: {e}")
            return False
    
    def update_quantity(self, store_id: int, sku: str, quantity_change: int):
        """Update inventory quantity (positive to add, negative to subtract)"""
        try:
            cursor = self.get_cursor()
            query = f"""
                UPDATE store_{store_id}
                SET quantity = quantity + %s
                WHERE sku = %s
            """
            cursor.execute(query, (quantity_change, sku))
            self.connection.commit()
            return True
        except Exception as e:
            logging.error(f"Error updating quantity: {e}")
            return False
    
    def get_inventory(self, store_id: int, sku: str = None):
        """Get inventory from a specific store"""
        try:
            cursor = self.get_cursor(dictionary=True)
            if sku:
                cursor.execute(f"SELECT * FROM store_{store_id} WHERE sku = %s", (sku,))
                return cursor.fetchone()
            else:
                cursor.execute(f"SELECT * FROM store_{store_id}")
                return cursor.fetchall()
        except Exception as e:
            logging.error(f"Error getting inventory: {e}")
            return None
    
    # ==================== USER MANAGEMENT ====================
    
    def create_user(self, username: str, email: str, phone: str = None, address: str = None):
        """Create a new user"""
        try:
            cursor = self.get_cursor()
            query = "INSERT INTO users (username, email, phone, address) VALUES (%s, %s, %s, %s)"
            cursor.execute(query, (username, email, phone, address))
            self.connection.commit()
            user_id = cursor.lastrowid
            logging.info(f"Created new user: {username} (ID: {user_id})")
            return user_id
        except Exception as e:
            logging.error(f"Error creating user: {e}")
            return None
    
    def get_user(self, user_id: int = None, username: str = None, email: str = None):
        """Get user by ID, username, or email"""
        try:
            cursor = self.get_cursor(dictionary=True)
            if user_id:
                cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
            elif username:
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            elif email:
                cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            else:
                return None
            return cursor.fetchone()
        except Exception as e:
            logging.error(f"Error getting user: {e}")
            return None
    
    def update_user(self, user_id: int, **kwargs):
        """Update user information"""
        try:
            cursor = self.get_cursor()
            allowed_fields = ['username', 'email', 'phone', 'address', 'status']
            updates = []
            values = []
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    updates.append(f"{key} = %s")
                    values.append(value)
            
            if not updates:
                return False
            
            values.append(user_id)
            query = f"UPDATE users SET {', '.join(updates)} WHERE user_id = %s"
            cursor.execute(query, tuple(values))
            self.connection.commit()
            return True
        except Exception as e:
            logging.error(f"Error updating user: {e}")
            return False
    
    # ==================== PURCHASE MANAGEMENT ====================
    
    def record_purchase(self, user_id: int, sku: str, product_title: str, store_id: int, 
                       quantity: int, unit_price: float, discount: float = 0.0, 
                       payment_method: str = None):
        """Record a purchase transaction"""
        try:
            cursor = self.get_cursor()
            
            # Calculate total price after discount
            discount_amount = (unit_price * quantity) * (discount / 100)
            total_price = (unit_price * quantity) - discount_amount
            
            # Insert purchase record
            query = """
                INSERT INTO purchase_history 
                (user_id, sku, product_title, store_id, quantity, unit_price, discount_applied, total_price, payment_method)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (user_id, sku, product_title, store_id, quantity, 
                                  unit_price, discount, total_price, payment_method))
            
            # Update user statistics
            update_query = """
                UPDATE users 
                SET total_purchases = total_purchases + 1,
                    total_amount_spent = total_amount_spent + %s,
                    last_purchase_date = CURRENT_TIMESTAMP
                WHERE user_id = %s
            """
            cursor.execute(update_query, (total_price, user_id))
            
            # Update inventory quantity
            self.update_quantity(store_id, sku, -quantity)
            
            self.connection.commit()
            purchase_id = cursor.lastrowid
            logging.info(f"Recorded purchase {purchase_id} for user {user_id}")
            return purchase_id
        except Exception as e:
            logging.error(f"Error recording purchase: {e}")
            self.connection.rollback()
            return None
    
    def get_user_purchase_history(self, user_id: int, limit: int = None):
        """Get purchase history for a user"""
        try:
            cursor = self.get_cursor(dictionary=True)
            query = """
                SELECT * FROM purchase_history 
                WHERE user_id = %s 
                ORDER BY purchase_date DESC
            """
            if limit:
                query += f" LIMIT {limit}"
            
            cursor.execute(query, (user_id,))
            return cursor.fetchall()
        except Exception as e:
            logging.error(f"Error getting purchase history: {e}")
            return []
    
    def get_purchase_frequency(self, user_id: int, sku: str = None):
        """
        Get purchase frequency for a user (optionally for a specific product)
        Returns total purchases and average time between purchases
        """
        try:
            cursor = self.get_cursor(dictionary=True)
            
            if sku:
                query = """
                    SELECT 
                        COUNT(*) as total_purchases,
                        SUM(quantity) as total_quantity,
                        MIN(purchase_date) as first_purchase,
                        MAX(purchase_date) as last_purchase,
                        AVG(total_price) as avg_purchase_amount
                    FROM purchase_history
                    WHERE user_id = %s AND sku = %s
                """
                cursor.execute(query, (user_id, sku))
            else:
                query = """
                    SELECT 
                        COUNT(*) as total_purchases,
                        SUM(quantity) as total_quantity,
                        MIN(purchase_date) as first_purchase,
                        MAX(purchase_date) as last_purchase,
                        AVG(total_price) as avg_purchase_amount
                    FROM purchase_history
                    WHERE user_id = %s
                """
                cursor.execute(query, (user_id,))
            
            result = cursor.fetchone()
            
            if result and result['total_purchases'] > 1:
                # Calculate days between first and last purchase
                first = result['first_purchase']
                last = result['last_purchase']
                days_span = (last - first).days
                
                if days_span > 0:
                    result['avg_days_between_purchases'] = days_span / (result['total_purchases'] - 1)
                else:
                    result['avg_days_between_purchases'] = 0
            
            return result
        except Exception as e:
            logging.error(f"Error getting purchase frequency: {e}")
            return None
    
    def get_purchase_intensity(self, user_id: int, days: int = 30):
        """
        Get purchase intensity (frequency and volume) over the last N days
        """
        try:
            cursor = self.get_cursor(dictionary=True)
            query = """
                SELECT 
                    COUNT(*) as purchases_count,
                    SUM(quantity) as total_items,
                    SUM(total_price) as total_spent,
                    AVG(total_price) as avg_transaction,
                    COUNT(DISTINCT sku) as unique_products
                FROM purchase_history
                WHERE user_id = %s 
                AND purchase_date >= DATE_SUB(NOW(), INTERVAL %s DAY)
            """
            cursor.execute(query, (user_id, days))
            result = cursor.fetchone()
            
            if result:
                result['period_days'] = days
                result['avg_purchases_per_day'] = result['purchases_count'] / days if days > 0 else 0
            
            return result
        except Exception as e:
            logging.error(f"Error getting purchase intensity: {e}")
            return None
    
    def get_user_favorite_products(self, user_id: int, limit: int = 10):
        """Get user's most frequently purchased products"""
        try:
            cursor = self.get_cursor(dictionary=True)
            query = """
                SELECT 
                    sku,
                    product_title,
                    COUNT(*) as purchase_count,
                    SUM(quantity) as total_quantity,
                    AVG(unit_price) as avg_price,
                    MAX(purchase_date) as last_purchased
                FROM purchase_history
                WHERE user_id = %s
                GROUP BY sku, product_title
                ORDER BY purchase_count DESC, total_quantity DESC
                LIMIT %s
            """
            cursor.execute(query, (user_id, limit))
            return cursor.fetchall()
        except Exception as e:
            logging.error(f"Error getting favorite products: {e}")
            return []
    
    def get_user_analytics(self, user_id: int):
        """Get comprehensive analytics for a user"""
        try:
            user = self.get_user(user_id=user_id)
            if not user:
                return None
            
            analytics = {
                'user_info': user,
                'purchase_frequency': self.get_purchase_frequency(user_id),
                'recent_intensity_30d': self.get_purchase_intensity(user_id, 30),
                'recent_intensity_90d': self.get_purchase_intensity(user_id, 90),
                'favorite_products': self.get_user_favorite_products(user_id, 5),
                'recent_purchases': self.get_user_purchase_history(user_id, 10)
            }
            
            return analytics
        except Exception as e:
            logging.error(f"Error getting user analytics: {e}")
            return None
