"""
FastAPI endpoint for Customer Support Agent
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from customer_support_agent import CustomerSupportAgent

app = FastAPI(
    title="Customer Support API",
    description="Post-purchase customer support - Order tracking, cancellations, returns, and refunds",
    version="1.0.0"
)

# Global agent instance
agent = None

class ChatRequest(BaseModel):
    """Request model for chat"""
    message: str
    user_id: Optional[str] = None
    order_id: Optional[str] = None
    session_id: Optional[str] = None
    
    class Config:
        schema_extra = {
            "example": {
                "message": "I want to check my order ORDER-001",
                "user_id": "1",
                "order_id": "ORDER-001"
            }
        }

class ChatResponse(BaseModel):
    """Response model for chat"""
    response: str
    order_info: Optional[dict] = None
    cancellation_eligible: Optional[dict] = None

class OrderInfo(BaseModel):
    """Order information model"""
    order_id: str
    user_id: str
    sku: str
    product_title: str
    quantity: int
    order_date: str
    status: str
    current_location: str
    tracking_number: str

@app.on_event("startup")
async def startup_event():
    """Initialize the agent on startup"""
    global agent
    try:
        agent = CustomerSupportAgent()
        print("✓ Customer Support Agent initialized")
    except Exception as e:
        print(f"✗ Failed to initialize agent: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("✓ Customer Support Agent shutting down")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Customer Support API - Post-Purchase Support",
        "version": "1.0.0",
        "capabilities": [
            "Order Tracking",
            "Cancellation Requests",
            "Return Requests",
            "Refund Inquiries"
        ],
        "endpoints": {
            "chat": "/chat (POST)",
            "order": "/order/{order_id} (GET)",
            "user_orders": "/user/{user_id}/orders (GET)",
            "check_cancellation": "/order/{order_id}/cancellation (GET)",
            "health": "/health (GET)",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "agent_initialized": agent is not None,
        "orders_loaded": len(agent.orders) if agent else 0
    }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat with customer support agent
    
    Handles post-purchase queries including:
    - Order tracking
    - Cancellation requests
    - Return requests
    - Refund inquiries
    """
    global agent
    
    if not agent:
        raise HTTPException(
            status_code=503,
            detail="Customer Support Agent not initialized"
        )
    
    if not request.message or not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )
    
    try:
        response = agent.chat(
            request.message,
            user_id=request.user_id,
            order_id=request.order_id
        )
        
        # Get order info if order_id provided
        order_info = None
        cancellation_info = None
        
        if request.order_id:
            order_info = agent.get_order_info(request.order_id)
            cancellation_info = agent.check_cancellation_eligibility(request.order_id)
        
        return {
            "response": response,
            "order_info": order_info,
            "cancellation_eligible": cancellation_info
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Chat failed: {str(e)}"
        )

@app.get("/order/{order_id}", response_model=OrderInfo)
async def get_order(order_id: str):
    """Get order information by order ID"""
    global agent
    
    if not agent:
        raise HTTPException(
            status_code=503,
            detail="Customer Support Agent not initialized"
        )
    
    order = agent.get_order_info(order_id)
    
    if not order:
        raise HTTPException(
            status_code=404,
            detail=f"Order {order_id} not found"
        )
    
    return order

@app.get("/user/{user_id}/orders")
async def get_user_orders(user_id: str):
    """Get all orders for a user"""
    global agent
    
    if not agent:
        raise HTTPException(
            status_code=503,
            detail="Customer Support Agent not initialized"
        )
    
    orders = agent.get_user_orders(user_id)
    
    return {
        "user_id": user_id,
        "order_count": len(orders),
        "orders": orders
    }

@app.get("/order/{order_id}/cancellation")
async def check_cancellation(order_id: str):
    """Check if an order can be cancelled"""
    global agent
    
    if not agent:
        raise HTTPException(
            status_code=503,
            detail="Customer Support Agent not initialized"
        )
    
    order = agent.get_order_info(order_id)
    
    if not order:
        raise HTTPException(
            status_code=404,
            detail=f"Order {order_id} not found"
        )
    
    eligibility = agent.check_cancellation_eligibility(order_id)
    
    return {
        "order_id": order_id,
        "order_status": order['status'],
        "eligibility": eligibility
    }

@app.post("/conversation/reset")
async def reset_conversation(session_id: Optional[str] = None):
    """Reset conversation history"""
    global agent
    
    if not agent:
        raise HTTPException(
            status_code=503,
            detail="Customer Support Agent not initialized"
        )
    
    agent.reset_conversation()
    
    return {
        "message": "Conversation reset successfully",
        "session_id": session_id
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
