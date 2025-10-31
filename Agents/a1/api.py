"""
FastAPI endpoint for Product Search Agent
Can be integrated into a larger API or used standalone
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from product_search_agent import ProductSearchAgent

app = FastAPI(
    title="Product Search API",
    description="AI-powered product search across multiple stores",
    version="1.0.0"
)

# Global agent instance
agent = None

class SearchRequest(BaseModel):
    """Request model for product search"""
    query: str
    
    class Config:
        schema_extra = {
            "example": {
                "query": "I need a laptop for gaming"
            }
        }

class ProductResult(BaseModel):
    """Product result model"""
    sku: str
    title: str
    image_url: str
    description: str
    rate: float
    discount: float
    final_price: float
    quantity: int
    store_id: int
    store_name: str
    store_type: str
    store_address: str

class SearchResponse(BaseModel):
    """Response model for product search"""
    products: list[ProductResult]
    count: int
    query: str

@app.on_event("startup")
async def startup_event():
    """Initialize the agent on startup"""
    global agent
    try:
        agent = ProductSearchAgent()
        print("✓ Product Search Agent initialized")
    except Exception as e:
        print(f"✗ Failed to initialize agent: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Close the agent on shutdown"""
    global agent
    if agent:
        agent.close()
        print("✓ Product Search Agent closed")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Product Search API",
        "version": "1.0.0",
        "endpoints": {
            "search": "/search (POST)",
            "health": "/health (GET)",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "agent_initialized": agent is not None
    }

@app.post("/search", response_model=SearchResponse)
async def search_products(request: SearchRequest):
    """
    Search for products across all stores based on natural language query
    
    Args:
        request: SearchRequest with query string
        
    Returns:
        SearchResponse with list of matched products or empty list (0 products found)
        
    Example:
        ```
        POST /search
        {
            "query": "I need a laptop for gaming"
        }
        
        Response:
        {
            "products": [...],
            "count": 2,
            "query": "I need a laptop for gaming"
        }
        ```
    """
    global agent
    
    if not agent:
        raise HTTPException(
            status_code=503,
            detail="Product Search Agent not initialized"
        )
    
    if not request.query or not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty"
        )
    
    try:
        products = agent.search_products(request.query)
        return {
            "products": products,
            "count": len(products),
            "query": request.query
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )

@app.get("/stores")
async def get_stores():
    """Get all active stores"""
    global agent
    
    if not agent:
        raise HTTPException(
            status_code=503,
            detail="Product Search Agent not initialized"
        )
    
    try:
        stores = agent.get_all_stores()
        return {
            "status": "success",
            "count": len(stores),
            "stores": stores
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch stores: {str(e)}"
        )

@app.get("/inventory/{store_id}")
async def get_store_inventory(store_id: int):
    """Get inventory for a specific store"""
    global agent
    
    if not agent:
        raise HTTPException(
            status_code=503,
            detail="Product Search Agent not initialized"
        )
    
    try:
        inventory = agent.get_store_inventory(store_id)
        return {
            "status": "success",
            "store_id": store_id,
            "count": len(inventory) if inventory else 0,
            "inventory": inventory
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch inventory: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
