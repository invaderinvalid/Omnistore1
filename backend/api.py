"""
Backend API - User Management & Purchase History
Centralized database operations for user profiles and purchase tracking
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from database_ops import DatabaseOps

app = FastAPI(
    title="OmniStore Backend API",
    description="User management, purchase history, and analytics",
    version="1.0.0"
)

# Global database instance
db = None

class UserCreate(BaseModel):
    """Model for creating a new user"""
    username: str
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None

class UserUpdate(BaseModel):
    """Model for updating user information"""
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    status: Optional[str] = None

class PurchaseCreate(BaseModel):
    """Model for recording a purchase"""
    user_id: int
    sku: str
    product_title: str
    store_id: int
    quantity: int
    unit_price: float
    discount: Optional[float] = 0.0
    payment_method: Optional[str] = None

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    global db
    try:
        db = DatabaseOps()
        print("✓ Backend Database initialized")
    except Exception as e:
        print(f"✗ Failed to initialize database: {e}")
        print("Make sure MySQL is running and credentials are set in .env")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global db
    if db:
        db.close()
    print("✓ Backend API shutting down")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "OmniStore Backend API",
        "version": "1.0.0",
        "capabilities": [
            "User Management",
            "Purchase History",
            "User Analytics",
            "Purchase Frequency Analysis"
        ],
        "endpoints": {
            "users": "/users (POST, GET)",
            "user_detail": "/users/{user_id} (GET, PUT)",
            "purchase": "/purchases (POST)",
            "user_purchases": "/users/{user_id}/purchases (GET)",
            "user_analytics": "/users/{user_id}/analytics (GET)",
            "health": "/health (GET)"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database_connected": db is not None
    }

# ==================== USER ENDPOINTS ====================

@app.post("/users")
async def create_user(user: UserCreate):
    """Create a new user"""
    global db
    
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    try:
        user_id = db.create_user(
            username=user.username,
            email=user.email,
            phone=user.phone,
            address=user.address
        )
        
        if user_id:
            return {
                "user_id": user_id,
                "message": "User created successfully"
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to create user")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    """Get user by ID"""
    global db
    
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    user = db.get_user(user_id=user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    return user

@app.get("/users/by-username/{username}")
async def get_user_by_username(username: str):
    """Get user by username"""
    global db
    
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    user = db.get_user(username=username)
    
    if not user:
        raise HTTPException(status_code=404, detail=f"User '{username}' not found")
    
    return user

@app.get("/users/by-email/{email}")
async def get_user_by_email(email: str):
    """Get user by email"""
    global db
    
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    user = db.get_user(email=email)
    
    if not user:
        raise HTTPException(status_code=404, detail=f"User with email '{email}' not found")
    
    return user

@app.put("/users/{user_id}")
async def update_user(user_id: int, user_update: UserUpdate):
    """Update user information"""
    global db
    
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    # Check if user exists
    existing_user = db.get_user(user_id=user_id)
    if not existing_user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    # Prepare update data
    update_data = {k: v for k, v in user_update.dict().items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    success = db.update_user(user_id, **update_data)
    
    if success:
        return {"message": "User updated successfully"}
    else:
        raise HTTPException(status_code=500, detail="Failed to update user")

# ==================== PURCHASE ENDPOINTS ====================

@app.post("/purchases")
async def record_purchase(purchase: PurchaseCreate):
    """Record a new purchase"""
    global db
    
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    try:
        purchase_id = db.record_purchase(
            user_id=purchase.user_id,
            sku=purchase.sku,
            product_title=purchase.product_title,
            store_id=purchase.store_id,
            quantity=purchase.quantity,
            unit_price=purchase.unit_price,
            discount=purchase.discount,
            payment_method=purchase.payment_method
        )
        
        if purchase_id:
            return {
                "purchase_id": purchase_id,
                "message": "Purchase recorded successfully"
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to record purchase")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/users/{user_id}/purchases")
async def get_user_purchases(user_id: int, limit: Optional[int] = None):
    """Get purchase history for a user"""
    global db
    
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    # Check if user exists
    user = db.get_user(user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    purchases = db.get_user_purchase_history(user_id, limit)
    
    return {
        "user_id": user_id,
        "purchase_count": len(purchases),
        "purchases": purchases
    }

@app.get("/users/{user_id}/purchase-frequency")
async def get_purchase_frequency(user_id: int, sku: Optional[str] = None):
    """Get purchase frequency for a user"""
    global db
    
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    frequency = db.get_purchase_frequency(user_id, sku)
    
    if not frequency:
        raise HTTPException(status_code=404, detail="No purchase data found")
    
    return frequency

@app.get("/users/{user_id}/favorite-products")
async def get_favorite_products(user_id: int, limit: int = 10):
    """Get user's most frequently purchased products"""
    global db
    
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    favorites = db.get_user_favorite_products(user_id, limit)
    
    return {
        "user_id": user_id,
        "favorite_count": len(favorites),
        "favorites": favorites
    }

@app.get("/users/{user_id}/analytics")
async def get_user_analytics(user_id: int):
    """Get comprehensive analytics for a user"""
    global db
    
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    analytics = db.get_user_analytics(user_id)
    
    if not analytics:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    return analytics

if __name__ == "__main__":
    import uvicorn
    print("="*80)
    print("Starting OmniStore Backend API")
    print("="*80)
    print("Make sure MySQL is running with the 'omnistore' database")
    print("Configure credentials in backend/.env file")
    print("="*80)
    uvicorn.run(app, host="0.0.0.0", port=8002)
