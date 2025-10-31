"""
Example usage of user management and purchase tracking features
"""
from database_ops import DatabaseOps
import json

def print_json(data, title=""):
    """Pretty print JSON data"""
    if title:
        print(f"\n{'='*80}")
        print(f"{title}")
        print('='*80)
    print(json.dumps(data, indent=2, default=str))

def main():
    # Initialize database operations
    db = DatabaseOps()
    
    print("="*80)
    print("USER MANAGEMENT & PURCHASE TRACKING DEMO")
    print("="*80)
    
    # 1. Create a new user
    print("\n1. Creating a new user...")
    user_id = db.create_user(
        username="john_doe",
        email="john@example.com",
        phone="+1-555-0123",
        address="123 Main St, City, State 12345"
    )
    print(f"✓ Created user with ID: {user_id}")
    
    # 2. Get user information
    print("\n2. Retrieving user information...")
    user = db.get_user(user_id=user_id)
    print_json(user, "User Information")
    
    # 3. Record some purchases
    print("\n3. Recording purchase transactions...")
    
    # Purchase 1
    purchase_id1 = db.record_purchase(
        user_id=user_id,
        sku="LAP-001",
        product_title="Gaming Laptop Pro",
        store_id=1,
        quantity=1,
        unit_price=1299.99,
        discount=10.0,
        payment_method="credit_card"
    )
    print(f"✓ Recorded purchase ID: {purchase_id1}")
    
    # Purchase 2
    purchase_id2 = db.record_purchase(
        user_id=user_id,
        sku="MOUSE-001",
        product_title="Gaming Mouse",
        store_id=1,
        quantity=2,
        unit_price=49.99,
        discount=5.0,
        payment_method="credit_card"
    )
    print(f"✓ Recorded purchase ID: {purchase_id2}")
    
    # Purchase 3 (same product again)
    purchase_id3 = db.record_purchase(
        user_id=user_id,
        sku="LAP-001",
        product_title="Gaming Laptop Pro",
        store_id=1,
        quantity=1,
        unit_price=1299.99,
        discount=15.0,
        payment_method="paypal"
    )
    print(f"✓ Recorded purchase ID: {purchase_id3}")
    
    # 4. Get purchase history
    print("\n4. Retrieving purchase history...")
    history = db.get_user_purchase_history(user_id, limit=10)
    print_json(history, "Purchase History")
    
    # 5. Get purchase frequency
    print("\n5. Analyzing purchase frequency...")
    frequency = db.get_purchase_frequency(user_id)
    print_json(frequency, "Overall Purchase Frequency")
    
    # Frequency for specific product
    laptop_frequency = db.get_purchase_frequency(user_id, sku="LAP-001")
    print_json(laptop_frequency, "Laptop Purchase Frequency")
    
    # 6. Get purchase intensity
    print("\n6. Analyzing purchase intensity...")
    intensity_30d = db.get_purchase_intensity(user_id, days=30)
    print_json(intensity_30d, "Purchase Intensity (Last 30 Days)")
    
    intensity_90d = db.get_purchase_intensity(user_id, days=90)
    print_json(intensity_90d, "Purchase Intensity (Last 90 Days)")
    
    # 7. Get favorite products
    print("\n7. Getting user's favorite products...")
    favorites = db.get_user_favorite_products(user_id, limit=5)
    print_json(favorites, "Favorite Products")
    
    # 8. Get comprehensive analytics
    print("\n8. Getting comprehensive user analytics...")
    analytics = db.get_user_analytics(user_id)
    print_json(analytics, "User Analytics")
    
    # 9. Update user information
    print("\n9. Updating user information...")
    db.update_user(user_id, phone="+1-555-9999", address="456 Oak Ave, New City")
    updated_user = db.get_user(user_id=user_id)
    print_json(updated_user, "Updated User Information")
    
    # Close connection
    db.close()
    print("\n" + "="*80)
    print("Demo completed successfully!")
    print("="*80)

if __name__ == "__main__":
    main()
