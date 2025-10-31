# OmniStore Backend API

Centralized database API for user management and purchase history tracking.

## Features

- 👤 **User Management** - Create, read, update user profiles
- 🛒 **Purchase Tracking** - Record and retrieve purchase history
- 📊 **User Analytics** - Purchase frequency, favorite products, spending patterns
- 📈 **Purchase Intensity** - Track buying patterns over time periods

## Database Setup

### Prerequisites

1. **MySQL Server** - Install and start MySQL
2. **Create Database**:
   ```sql
   CREATE DATABASE omnistore;
   ```

3. **Configure `.env` file**:
   ```env
   MYSQL_HOST=localhost
   MYSQL_USER=root
   MYSQL_PASSWORD=your_password
   MYSQL_DATABASE=omnistore
   ```

### Tables

The API automatically creates these tables on startup:

- **users** - User profiles and statistics
- **purchase_history** - Transaction records
- **ids** - Store/warehouse identifiers
- **products** - Product catalog
- **store_{id}** - Inventory tables per store

## Installation

```bash
cd backend
pip install -r requirements.txt
```

## Running

```bash
python api.py
```

Backend API will start on **http://localhost:8002**

## API Endpoints

### User Management

#### Create User
```http
POST /users
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "address": "123 Main St"
}
```

#### Get User
```http
GET /users/{user_id}
GET /users/by-username/{username}
GET /users/by-email/{email}
```

#### Update User
```http
PUT /users/{user_id}
Content-Type: application/json

{
  "phone": "+9876543210",
  "address": "456 Oak Ave"
}
```

### Purchase Management

#### Record Purchase
```http
POST /purchases
Content-Type: application/json

{
  "user_id": 1,
  "sku": "LAPTOP-001",
  "product_title": "Gaming Laptop",
  "store_id": 1,
  "quantity": 1,
  "unit_price": 1299.99,
  "discount": 10.0,
  "payment_method": "credit_card"
}
```

#### Get User Purchase History
```http
GET /users/{user_id}/purchases?limit=10
```

### Analytics

#### Get Purchase Frequency
```http
GET /users/{user_id}/purchase-frequency
GET /users/{user_id}/purchase-frequency?sku=LAPTOP-001
```

#### Get Favorite Products
```http
GET /users/{user_id}/favorite-products?limit=5
```

#### Get User Analytics (Comprehensive)
```http
GET /users/{user_id}/analytics
```

Returns:
- User profile
- Purchase frequency statistics
- 30-day and 90-day intensity metrics
- Top 5 favorite products
- Recent 10 purchases

## Health Check

```http
GET /health
```

## Interactive Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8002/docs
- **ReDoc**: http://localhost:8002/redoc

## Integration with Agents

The backend API is designed to work with:
- **Agent a1** (Product Search) - Can query user purchase history for personalized recommendations
- **Agent a2** (Customer Support) - Can access order history and user profiles
- **Orchestrator** - Can coordinate between agents using user data

### Example Integration

```python
# In agent code
import httpx

async def get_user_preferences(user_id: int):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"http://localhost:8002/users/{user_id}/favorite-products")
        return response.json()
```

## Usage Examples

### Python Client

```python
import requests

BASE_URL = "http://localhost:8002"

# Create a user
response = requests.post(f"{BASE_URL}/users", json={
    "username": "alice",
    "email": "alice@example.com"
})
user_id = response.json()["user_id"]

# Record a purchase
requests.post(f"{BASE_URL}/purchases", json={
    "user_id": user_id,
    "sku": "PHONE-123",
    "product_title": "Smartphone X",
    "store_id": 1,
    "quantity": 1,
    "unit_price": 799.99
})

# Get analytics
analytics = requests.get(f"{BASE_URL}/users/{user_id}/analytics").json()
print(analytics)
```

### JavaScript/TypeScript Client

```typescript
const BASE_URL = "http://localhost:8002";

// Create user
const createUser = async () => {
  const response = await fetch(`${BASE_URL}/users`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      username: "bob",
      email: "bob@example.com"
    })
  });
  return await response.json();
};

// Get analytics
const getAnalytics = async (userId: number) => {
  const response = await fetch(`${BASE_URL}/users/${userId}/analytics`);
  return await response.json();
};
```

## Troubleshooting

### Database Connection Error
```
Error: Database connection error
```
**Solution**: 
- Ensure MySQL is running
- Check credentials in `.env`
- Create the database: `CREATE DATABASE omnistore;`

### Table Creation Failed
```
Error creating users table
```
**Solution**:
- Check MySQL user has CREATE TABLE privileges
- Grant privileges: `GRANT ALL PRIVILEGES ON omnistore.* TO 'root'@'localhost';`

### Import Error
```
ModuleNotFoundError: No module named 'database_ops'
```
**Solution**:
- Ensure you're in the backend directory
- Run `pip install -r requirements.txt`

## Architecture

```
┌─────────────────┐
│   Frontend UI   │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Orchestrator   │ ←─────┐
│   (port 9000)   │       │
└────────┬────────┘       │
         │                │
    ┌────┴─────┐         │
    ↓          ↓         │
┌────────┐ ┌────────┐   │
│   a1   │ │   a2   │   │
│ :8000  │ │ :8001  │   │
└────┬───┘ └───┬────┘   │
     │         │         │
     └────┬────┘         │
          ↓              │
    ┌─────────────┐      │
    │  Backend    │ ←────┘
    │  API :8002  │
    └──────┬──────┘
           │
           ↓
    ┌─────────────┐
    │    MySQL    │
    │  Database   │
    └─────────────┘
```

## License

Part of the OmniStore AI project.
