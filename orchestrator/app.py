"""
Orchestrator - Central hub for managing multiple AI agents
Routes requests to appropriate agent based on user intent
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="AI Agent Orchestrator",
    description="Central hub managing Product Search Agent (a1) and Customer Support Agent (a2)",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*"  # Remove in production
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Agent service URLs
PRODUCT_SEARCH_URL = os.getenv("PRODUCT_SEARCH_URL", "http://localhost:8000")
CUSTOMER_SUPPORT_URL = os.getenv("CUSTOMER_SUPPORT_URL", "http://localhost:8001")

class UnifiedChatRequest(BaseModel):
    """Unified chat request model"""
    message: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    context: Optional[Dict] = None  # Additional context like order_id, product preferences, etc.
    
    class Config:
        schema_extra = {
            "example": {
                "message": "I need a gaming laptop",
                "user_id": "123",
                "session_id": "abc-def-ghi"
            }
        }

class UnifiedChatResponse(BaseModel):
    """Unified chat response model"""
    agent: str  # "product_search", "customer_support", or "orchestrator"
    response: str
    data: Optional[Dict] = None
    suggestions: Optional[List[str]] = None
    intent: Optional[str] = None

class AgentStatus(BaseModel):
    """Agent status model"""
    name: str
    url: str
    status: str
    healthy: bool

async def detect_intent(message: str, context: Optional[Dict] = None) -> str:
    """
    Detect user intent to route to appropriate agent
    
    Returns:
        - "product_search": User wants to browse/search products
        - "customer_support": User has post-purchase queries
        - "unknown": Cannot determine intent
    """
    message_lower = message.lower()
    
    # Customer support keywords
    support_keywords = [
        'order', 'track', 'cancel', 'return', 'refund', 'delivery',
        'where is', 'status', 'shipped', 'delivered', 'warehouse',
        'order-', 'tracking', 'purchase'
    ]
    
    # Product search keywords
    search_keywords = [
        'search', 'find', 'looking for', 'need', 'want', 'buy',
        'show me', 'available', 'laptop', 'phone', 'product',
        'price', 'shop', 'browse', 'recommend'
    ]
    
    # Check context for order_id
    if context and context.get('order_id'):
        return "customer_support"
    
    # Check for support keywords
    support_score = sum(1 for keyword in support_keywords if keyword in message_lower)
    search_score = sum(1 for keyword in search_keywords if keyword in message_lower)
    
    if support_score > search_score:
        return "customer_support"
    elif search_score > support_score:
        return "product_search"
    else:
        # Default to product search for ambiguous queries
        return "product_search"

@app.get("/")
async def root():
    """Root endpoint with orchestrator information"""
    return {
        "service": "AI Agent Orchestrator",
        "version": "1.0.0",
        "description": "Central hub managing multiple AI agents",
        "agents": {
            "a1_product_search": {
                "url": PRODUCT_SEARCH_URL,
                "capabilities": ["Product search", "Recommendations", "Inventory queries"]
            },
            "a2_customer_support": {
                "url": CUSTOMER_SUPPORT_URL,
                "capabilities": ["Order tracking", "Cancellations", "Returns", "Refunds"]
            }
        },
        "endpoints": {
            "chat": "/chat (POST) - Unified chat interface",
            "search": "/search (POST) - Direct product search",
            "support": "/support (POST) - Direct customer support",
            "order": "/order/{order_id} (GET) - Get order details",
            "health": "/health (GET) - System health check"
        }
    }

@app.get("/health")
async def health_check():
    """Check health of orchestrator and all agents"""
    agents = []
    
    # Check Product Search Agent (a1)
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{PRODUCT_SEARCH_URL}/health", timeout=5.0)
            agents.append(AgentStatus(
                name="Product Search (a1)",
                url=PRODUCT_SEARCH_URL,
                status="online",
                healthy=response.status_code == 200
            ))
    except Exception as e:
        agents.append(AgentStatus(
            name="Product Search (a1)",
            url=PRODUCT_SEARCH_URL,
            status=f"offline: {str(e)}",
            healthy=False
        ))
    
    # Check Customer Support Agent (a2)
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{CUSTOMER_SUPPORT_URL}/health", timeout=5.0)
            agents.append(AgentStatus(
                name="Customer Support (a2)",
                url=CUSTOMER_SUPPORT_URL,
                status="online",
                healthy=response.status_code == 200
            ))
    except Exception as e:
        agents.append(AgentStatus(
            name="Customer Support (a2)",
            url=CUSTOMER_SUPPORT_URL,
            status=f"offline: {str(e)}",
            healthy=False
        ))
    
    all_healthy = all(agent.healthy for agent in agents)
    
    return {
        "orchestrator": "healthy",
        "all_agents_healthy": all_healthy,
        "agents": agents
    }

@app.post("/chat", response_model=UnifiedChatResponse)
async def unified_chat(request: UnifiedChatRequest):
    """
    Unified chat interface - automatically routes to appropriate agent
    
    This is the main endpoint the frontend should use.
    It detects intent and forwards to the right agent.
    """
    
    # Detect intent
    intent = await detect_intent(request.message, request.context)
    
    try:
        if intent == "customer_support":
            # Route to Customer Support Agent (a2)
            async with httpx.AsyncClient() as client:
                order_id = request.context.get('order_id') if request.context else None
                
                payload = {
                    "message": request.message,
                    "user_id": request.user_id,
                    "order_id": order_id,
                    "session_id": request.session_id
                }
                
                response = await client.post(
                    f"{CUSTOMER_SUPPORT_URL}/chat",
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return UnifiedChatResponse(
                        agent="customer_support",
                        response=data.get("response", ""),
                        data={
                            "order_info": data.get("order_info"),
                            "cancellation_eligible": data.get("cancellation_eligible")
                        },
                        intent=intent,
                        suggestions=["Track another order", "Return an item", "Contact support"]
                    )
                else:
                    raise HTTPException(status_code=response.status_code, detail="Customer support agent error")
        
        else:  # product_search
            # Route to Product Search Agent (a1)
            async with httpx.AsyncClient() as client:
                payload = {
                    "query": request.message
                }
                
                response = await client.post(
                    f"{PRODUCT_SEARCH_URL}/search",
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    products = data.get("products", [])
                    count = data.get("count", 0)
                    
                    if count > 0:
                        response_text = f"I found {count} product(s) matching your search:"
                        suggestions = ["Show more details", "Filter by price", "Search something else"]
                    else:
                        response_text = "I couldn't find any products matching your search. Try different keywords."
                        suggestions = ["Browse all products", "Search for laptops", "Search for phones"]
                    
                    return UnifiedChatResponse(
                        agent="product_search",
                        response=response_text,
                        data={
                            "products": products,
                            "count": count,
                            "query": data.get("query")
                        },
                        intent=intent,
                        suggestions=suggestions
                    )
                else:
                    raise HTTPException(status_code=response.status_code, detail="Product search agent error")
    
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Agent timeout")
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"Cannot reach agent: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Orchestrator error: {str(e)}")

@app.post("/search")
async def direct_product_search(query: str, user_id: Optional[str] = None):
    """Direct product search (bypasses intent detection)"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{PRODUCT_SEARCH_URL}/search",
                json={"query": query},
                timeout=30.0
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(status_code=response.status_code, detail="Product search failed")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/support")
async def direct_customer_support(
    message: str,
    user_id: Optional[str] = None,
    order_id: Optional[str] = None
):
    """Direct customer support (bypasses intent detection)"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{CUSTOMER_SUPPORT_URL}/chat",
                json={
                    "message": message,
                    "user_id": user_id,
                    "order_id": order_id
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(status_code=response.status_code, detail="Customer support failed")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/order/{order_id}")
async def get_order(order_id: str):
    """Get order information from customer support agent"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{CUSTOMER_SUPPORT_URL}/order/{order_id}",
                timeout=10.0
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
            else:
                raise HTTPException(status_code=response.status_code, detail="Failed to fetch order")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/user/{user_id}/orders")
async def get_user_orders(user_id: str):
    """Get all orders for a user"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{CUSTOMER_SUPPORT_URL}/user/{user_id}/orders",
                timeout=10.0
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(status_code=response.status_code, detail="Failed to fetch orders")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stores")
async def get_stores():
    """Get all available stores from product search agent"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{PRODUCT_SEARCH_URL}/stores",
                timeout=10.0
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(status_code=response.status_code, detail="Failed to fetch stores")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("="*80)
    print("Starting AI Agent Orchestrator")
    print("="*80)
    print(f"Product Search Agent (a1): {PRODUCT_SEARCH_URL}")
    print(f"Customer Support Agent (a2): {CUSTOMER_SUPPORT_URL}")
    print("Orchestrator: http://localhost:9000")
    print("="*80)
    uvicorn.run(app, host="0.0.0.0", port=9000)
