# Customer Support Agent (a2) 🛟

AI-powered customer support agent for **post-purchase queries only**.

## Features ✨

- **Order Tracking** - Real-time order status and location
- **Smart Cancellation** - Automatic eligibility check based on order status
- **Return Management** - Handle return requests for delivered items
- **Refund Support** - Direct to human executive for refund processing
- **Conversation Memory** - Maintains context throughout the chat
- **Post-Purchase Only** - Strictly handles orders already placed

## Order Status Types 📦

### 1. **IN WAREHOUSE** ✅
- **Status**: Order hasn't left the warehouse
- **Can Cancel**: YES
- **Refund**: Immediate refund initiation
- **Action**: Full cancellation available

### 2. **IN TRANSIT** 🚚
- **Status**: Order is being shipped
- **Can Cancel**: NO
- **Refund**: After return only
- **Action**: Must wait for delivery, then can return

### 3. **DELIVERED** 📬
- **Status**: Order has been delivered
- **Can Cancel**: NO
- **Refund**: After return only
- **Action**: Can initiate return process

## Setup 🚀

### 1. Install Dependencies
```powershell
cd d:\fd\Agents\a2
pip install -r requirements.txt
```

### 2. Configure API Key
Make sure your `.env` file in `d:\fd\backend\` has:
```env
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Verify Delivery Data
Check `deliverydemo.txt` has order data in format:
```
ORDER-001|1|LAP-001|Gaming Laptop Pro|1|2025-10-28 10:30:00|in_warehouse|Main Warehouse|TRK1001
```

## Usage 📖

### Option 1: Interactive Chat Interface

```powershell
python chat_interface.py
```

**Features:**
- Interactive conversation
- Auto-detects order IDs in messages
- View all user orders with `orders` command
- Reset conversation with `reset` command

**Example:**
```
You: Hi, I want to check my order ORDER-001
Agent: [Provides order status and tracking information]

You: Can I cancel it?
Agent: [Checks eligibility and provides cancellation options]
```

### Option 2: Python API

```python
from customer_support_agent import CustomerSupportAgent

# Initialize agent
agent = CustomerSupportAgent()

# Track order
response = agent.chat(
    "What's the status of my order ORDER-001?",
    user_id="1",
    order_id="ORDER-001"
)
print(response)

# Request cancellation
response = agent.chat(
    "I want to cancel my order",
    user_id="1",
    order_id="ORDER-001"
)
print(response)

# Check eligibility directly
eligibility = agent.check_cancellation_eligibility("ORDER-001")
print(eligibility)
```

### Option 3: REST API Server

```powershell
python api.py
```

Visit `http://localhost:8001/docs` for interactive API documentation.

**API Endpoints:**

#### Chat
```bash
POST /chat
{
  "message": "I want to cancel my order ORDER-001",
  "user_id": "1",
  "order_id": "ORDER-001"
}
```

#### Get Order Info
```bash
GET /order/ORDER-001
```

#### Get User Orders
```bash
GET /user/1/orders
```

#### Check Cancellation Eligibility
```bash
GET /order/ORDER-001/cancellation
```

## Conversation Examples 💬

### Example 1: Order Tracking
```
User: Hi, where is my order ORDER-002?
Agent: Hello! Let me check that for you.

Order Details:
- Order ID: ORDER-002
- Product: Gaming Mouse (Quantity: 2)
- Status: IN TRANSIT
- Current Location: Distribution Center - Chicago
- Tracking Number: TRK1002
- Order Date: 2025-10-27 14:20:00

Your order is currently in transit and should arrive soon!
```

### Example 2: Cancellation (Eligible)
```
User: I need to cancel ORDER-007
Agent: I can help you with that!

Your order ORDER-007 (Gaming Headset) is currently IN WAREHOUSE
and can be cancelled. 

✅ CANCELLATION ELIGIBLE
- Full refund will be initiated immediately
- Order will not be dispatched

Would you like me to proceed with the cancellation?
```

### Example 3: Cancellation (Not Eligible - In Transit)
```
User: Can I cancel ORDER-002?
Agent: I've checked your order ORDER-002 (Gaming Mouse).

❌ CANCELLATION NOT AVAILABLE
- Your order has already left the warehouse
- Current location: Distribution Center - Chicago
- Status: IN TRANSIT

However, you can:
1. Wait for delivery
2. Refuse the package or
3. Initiate a return after delivery

Would you like help with the return process?
```

### Example 4: Return Request
```
User: I want to return ORDER-003
Agent: I can help you with the return process.

Your order ORDER-003 (Gaming Desk) was delivered on 2025-10-26.

To initiate a return:
1. Ensure the product is in original condition
2. Keep all packaging and accessories
3. Returns accepted within 30 days of delivery

Would you like to proceed with the return request?
```

### Example 5: Refund Inquiry
```
User: When will I get my refund?
Agent: For refund processing assistance, please wait while I connect 
you with a customer service executive who will assist you with the 
refund process and provide specific timelines.

An executive will be with you shortly!
```

### Example 6: Pre-Purchase Query (Rejected)
```
User: What laptops do you have?
Agent: I can only assist with post-purchase queries such as order 
tracking, cancellations, returns, and refunds. 

For product browsing and purchase assistance, please use our 
shopping interface or product search feature.

Do you have any questions about an existing order?
```

## Commands 🎮

### In Chat Interface:
- `quit` or `exit` - End conversation
- `reset` - Start new conversation
- `orders` - View your orders (if User ID provided)

## API Response Format 📋

```json
{
  "response": "AI agent response text",
  "order_info": {
    "order_id": "ORDER-001",
    "product_title": "Gaming Laptop Pro",
    "status": "in_warehouse",
    "current_location": "Main Warehouse",
    "tracking_number": "TRK1001"
  },
  "cancellation_eligible": {
    "eligible": true,
    "reason": "Order is still in warehouse",
    "action": "cancellation",
    "refund_eligible": true
  }
}
```

## Restrictions ⚠️

The agent **strictly handles POST-PURCHASE queries only**:

✅ **Allowed:**
- Order status and tracking
- Cancellation requests
- Return requests
- Refund inquiries
- Delivery issues

❌ **Not Allowed:**
- Product browsing
- Shopping recommendations
- New order placement
- Pre-purchase questions
- Account creation

## Testing 🧪

Run the example script:
```powershell
python customer_support_agent.py
```

This demonstrates:
1. Order tracking
2. Cancellation (eligible)
3. Cancellation (not eligible - in transit)
4. Return request (delivered)
5. Refund inquiry
6. Pre-purchase query rejection

## Integration with Product Search (a1) 🔗

- **a1 (Product Search)**: Pre-purchase - browsing, searching, recommendations
- **a2 (Customer Support)**: Post-purchase - tracking, cancellations, returns

Users should be directed to:
- **a1** for shopping and product discovery
- **a2** for order support after purchase

## Files 📁

- `customer_support_agent.py` - Main agent class
- `chat_interface.py` - Interactive chat CLI
- `api.py` - REST API server
- `deliverydemo.txt` - Order/delivery data
- `requirements.txt` - Dependencies
- `README.md` - Documentation

## Error Handling 🔧

The agent handles:
- Invalid order IDs
- Missing user information
- API failures
- Conversation context limits

## Future Enhancements 🚀

- Database integration for real order data
- Multi-language support
- Voice interface
- Integration with payment gateway for refunds
- Email/SMS notifications
- Advanced analytics and reporting
