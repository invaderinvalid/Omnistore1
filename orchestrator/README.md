# AI Agent Orchestrator 🎯

Central hub that manages communication between the frontend and all AI agents.

## Architecture 🏗️

```
Frontend (Next.js)
       ↓
Orchestrator (Port 9000)
    ↙      ↘
  a1        a2
Product   Customer
Search    Support
(8000)    (8001)
```

## Features ✨

### 1. **Intelligent Intent Detection**
Automatically routes requests to the right agent:
- Product search queries → a1 (Product Search Agent)
- Order/support queries → a2 (Customer Support Agent)

### 2. **Unified Chat Interface**
Single `/chat` endpoint for frontend - no need to manage multiple agents

### 3. **Health Monitoring**
Checks status of all agents and provides system health

### 4. **CORS Enabled**
Ready for frontend integration with Next.js/React

### 5. **Direct Agent Access**
Bypass intent detection when you know which agent to use

## Setup 🚀

### 1. Install Dependencies
```powershell
cd d:\fd\orchestrator
pip install -r requirements.txt
```

### 2. Configure Environment
Edit `.env` file:
```env
PRODUCT_SEARCH_URL=http://localhost:8000
CUSTOMER_SUPPORT_URL=http://localhost:8001
```

### 3. Start All Services

**Terminal 1 - Product Search Agent (a1):**
```powershell
cd d:\fd\Agents\a1
python api.py
# Runs on port 8000
```

**Terminal 2 - Customer Support Agent (a2):**
```powershell
cd d:\fd\Agents\a2
python api.py
# Runs on port 8001
```

**Terminal 3 - Orchestrator:**
```powershell
cd d:\fd\orchestrator
python app.py
# Runs on port 9000
```

## API Endpoints 📡

### Main Endpoint (Use This!)

#### `POST /chat` - Unified Chat Interface
The frontend should primarily use this endpoint.

**Request:**
```json
{
  "message": "I need a gaming laptop",
  "user_id": "123",
  "session_id": "abc-def",
  "context": {
    "order_id": "ORDER-001"  // Optional
  }
}
```

**Response:**
```json
{
  "agent": "product_search",  // or "customer_support"
  "response": "I found 5 product(s) matching your search:",
  "data": {
    "products": [...],
    "count": 5
  },
  "intent": "product_search",
  "suggestions": ["Show more details", "Filter by price"]
}
```

### Direct Agent Endpoints

#### `POST /search` - Direct Product Search
Bypass intent detection, go straight to a1.

```bash
POST /search?query=laptop
```

#### `POST /support` - Direct Customer Support
Bypass intent detection, go straight to a2.

```json
POST /support
{
  "message": "Where is my order?",
  "user_id": "123",
  "order_id": "ORDER-001"
}
```

### Utility Endpoints

#### `GET /health` - System Health
Check if all agents are running.

```json
{
  "orchestrator": "healthy",
  "all_agents_healthy": true,
  "agents": [
    {
      "name": "Product Search (a1)",
      "url": "http://localhost:8000",
      "status": "online",
      "healthy": true
    },
    {
      "name": "Customer Support (a2)",
      "url": "http://localhost:8001",
      "status": "online",
      "healthy": true
    }
  ]
}
```

#### `GET /order/{order_id}` - Get Order
```bash
GET /order/ORDER-001
```

#### `GET /user/{user_id}/orders` - Get User Orders
```bash
GET /user/123/orders
```

#### `GET /stores` - Get All Stores
```bash
GET /stores
```

## Intent Detection Logic 🧠

### Routes to **Customer Support (a2)** when:
- Message contains: "order", "track", "cancel", "return", "refund", "delivery"
- Context includes `order_id`
- Keywords: "where is", "status", "shipped", "delivered"

### Routes to **Product Search (a1)** when:
- Message contains: "search", "find", "looking for", "need", "want", "buy"
- Keywords: "show me", "available", "laptop", "phone", "product", "price"
- **Default** for ambiguous queries

## Frontend Integration 💻

### Next.js/React Example

```typescript
// lib/orchestrator.ts
const ORCHESTRATOR_URL = 'http://localhost:9000';

export async function chat(message: string, userId?: string, context?: any) {
  const response = await fetch(`${ORCHESTRATOR_URL}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message,
      user_id: userId,
      context
    })
  });
  
  return response.json();
}

export async function getOrderStatus(orderId: string) {
  const response = await fetch(`${ORCHESTRATOR_URL}/order/${orderId}`);
  return response.json();
}

export async function searchProducts(query: string) {
  const response = await fetch(
    `${ORCHESTRATOR_URL}/search?query=${encodeURIComponent(query)}`,
    { method: 'POST' }
  );
  return response.json();
}
```

### Usage in Component

```typescript
// components/ChatBox.tsx
import { chat } from '@/lib/orchestrator';

function ChatBox() {
  const [message, setMessage] = useState('');
  const [response, setResponse] = useState(null);
  
  const handleSend = async () => {
    const result = await chat(message, userId);
    
    if (result.agent === 'product_search') {
      // Display products
      const products = result.data.products;
      renderProducts(products);
    } else if (result.agent === 'customer_support') {
      // Display order info
      const orderInfo = result.data.order_info;
      renderOrderInfo(orderInfo);
    }
    
    setResponse(result.response);
  };
  
  return (
    <div>
      <input value={message} onChange={(e) => setMessage(e.target.value)} />
      <button onClick={handleSend}>Send</button>
      {response && <div>{response}</div>}
    </div>
  );
}
```

## Example Requests 📝

### Product Search
```bash
curl -X POST http://localhost:9000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I need a gaming laptop",
    "user_id": "123"
  }'
```

**Response:**
```json
{
  "agent": "product_search",
  "response": "I found 3 product(s) matching your search:",
  "data": {
    "products": [
      {
        "sku": "LAP-001",
        "title": "Gaming Laptop Pro",
        "price": 1299.99
      }
    ],
    "count": 3
  },
  "intent": "product_search"
}
```

### Customer Support
```bash
curl -X POST http://localhost:9000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Where is my order ORDER-001?",
    "user_id": "123",
    "context": {"order_id": "ORDER-001"}
  }'
```

**Response:**
```json
{
  "agent": "customer_support",
  "response": "Your order is currently in transit...",
  "data": {
    "order_info": {
      "order_id": "ORDER-001",
      "status": "in_transit",
      "tracking_number": "TRK1001"
    },
    "cancellation_eligible": {
      "eligible": false,
      "action": "return_after_delivery"
    }
  },
  "intent": "customer_support"
}
```

## Testing 🧪

### Test with PowerShell

```powershell
# Test unified chat
Invoke-RestMethod -Uri "http://localhost:9000/chat" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"message": "gaming laptop", "user_id": "123"}'

# Check health
Invoke-RestMethod -Uri "http://localhost:9000/health"

# Get order
Invoke-RestMethod -Uri "http://localhost:9000/order/ORDER-001"
```

### Visit API Docs
```
http://localhost:9000/docs
```

## Error Handling ⚠️

The orchestrator handles:
- Agent timeouts (30s for chat, 10s for data requests)
- Connection failures
- Agent unavailability
- Invalid requests

## Production Considerations 🚀

### 1. **Update CORS Settings**
```python
allow_origins=["https://yourdomain.com"]
```

### 2. **Use Environment Variables**
```env
ORCHESTRATOR_PORT=9000
PRODUCT_SEARCH_URL=https://api.yourdomain.com/search
CUSTOMER_SUPPORT_URL=https://api.yourdomain.com/support
```

### 3. **Add Authentication**
Implement JWT or API key authentication

### 4. **Add Rate Limiting**
Prevent abuse with rate limiting middleware

### 5. **Add Logging**
Use logging for monitoring and debugging

### 6. **Deploy All Services**
- Orchestrator: Main entry point
- Agent a1: Product Search
- Agent a2: Customer Support

## Architecture Benefits ✅

1. **Single Entry Point** - Frontend only talks to orchestrator
2. **Intelligent Routing** - Automatic agent selection
3. **Scalability** - Add more agents easily
4. **Fault Tolerance** - Graceful handling of agent failures
5. **Monitoring** - Centralized health checks
6. **CORS Handling** - Frontend-ready

## Quick Start 🏃

```powershell
# Start all services
cd d:\fd

# Terminal 1
cd Agents\a1
python api.py

# Terminal 2
cd Agents\a2
python api.py

# Terminal 3
cd orchestrator
python app.py

# Open browser
# http://localhost:9000/docs
```

Done! Your frontend can now use `http://localhost:9000/chat` for everything! 🎉
