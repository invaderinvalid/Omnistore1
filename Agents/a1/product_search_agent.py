from openai import OpenAI
from typing import List, Dict
import os
from dotenv import load_dotenv
import sys
import json
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from backend.database_ops import DatabaseOps

load_dotenv()

class ProductSearchAgent:
    """Agent to search for products across all stores based on description"""
    
    def __init__(self):
        """Initialize the agent with OpenAI API"""
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-4"
        self.db_ops = DatabaseOps()
        
    def get_all_stores(self) -> List[Dict]:
        """Retrieve all active stores from the database"""
        try:
            cursor = self.db_ops.get_cursor(dictionary=True)
            cursor.execute("SELECT * FROM ids WHERE status = 'active'")
            stores = cursor.fetchall()
            return stores if stores else []
        except Exception as e:
            print(f"Error fetching stores: {e}")
            return []
    
    def get_store_inventory(self, store_id: int) -> List[Dict]:
        """Get all inventory items from a specific store"""
        try:
            return self.db_ops.get_inventory(store_id)
        except Exception as e:
            print(f"Error fetching inventory for store {store_id}: {e}")
            return []
    
    def _search_with_ai(self, search_query: str, inventory_context: str) -> str:
        """Use OpenAI to analyze and match products"""
        system_prompt = """You are an expert product search specialist with deep knowledge 
        of inventory management and product matching. You excel at understanding product 
        descriptions and finding the most relevant matches based on user queries. 
        You analyze product titles, descriptions, and availability across multiple stores.
        
        Your task is to find the best matching products and return their SKUs.
        If no products match, return "NO MATCHES FOUND"."""
        
        user_prompt = f"""
Search Query: "{search_query}"

Available Inventory:
{inventory_context}

Instructions:
1. Analyze the search query to understand what product the user is looking for
2. Compare the search query against all available products
3. Identify products that match based on:
   - Product title similarity
   - Product description relevance
   - Semantic meaning and context
4. Consider product availability (quantity > 0)
5. List the SKUs of ALL matching products, ordered by relevance

Output Format:
- If matches found: List only the SKUs of matching products, one per line
- If no matches: Return exactly "NO MATCHES FOUND"

Example output if matches found:
SKU-001
SKU-002
SKU-003
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error calling OpenAI API: {e}")
            return "NO MATCHES FOUND"
    
    def search_products(self, search_query: str) -> List[Dict]:
        """
        Search for products across all stores based on description
        
        Args:
            search_query: Natural language description of the product to search for
            
        Returns:
            List of matching products ready to render, or empty list if no matches (0 products found)
        """
        # Get all stores and their inventories
        stores = self.get_all_stores()
        
        if not stores:
            return []
        
        # Gather all inventory data
        all_inventory = []
        for store in stores:
            store_id = store['id']
            inventory = self.get_store_inventory(store_id)
            if inventory:
                for item in inventory:
                    item['store_id'] = store_id
                    item['store_name'] = store['title']
                    item['store_type'] = store['type']
                    item['store_address'] = store['address']
                    all_inventory.append(item)
        
        if not all_inventory:
            return []
        
        # Create inventory context for the AI
        inventory_context = self._format_inventory_for_agent(all_inventory)
        
        # Use OpenAI to find matching products
        result = self._search_with_ai(search_query, inventory_context)
        
        # Parse and format the results - returns list of products or empty list
        products = self._format_results(result, all_inventory, search_query)
        
        return products
    
    def _format_inventory_for_agent(self, inventory: List[Dict]) -> str:
        """Format inventory data for agent consumption"""
        formatted = []
        for idx, item in enumerate(inventory, 1):
            # Get image URL - handle both possible field names
            image_url = item.get('product_image_url') or item.get('product_imagae_url', '')
            rate = item.get('rate', 0.0)
            discount = item.get('discount', 0.0)
            
            formatted.append(f"""
Product {idx}:
- SKU: {item['sku']}
- Title: {item['product_title']}
- Image URL: {image_url if image_url else 'No image'}
- Description: {item['product_description']}
- Rate: ${rate}
- Discount: {discount}%
- Quantity: {item['quantity']}
- Store: {item['store_name']} ({item['store_type']})
- Location: {item['store_address']}
---""")
        return "\n".join(formatted)
    
    def _format_results(self, ai_result: str, inventory: List[Dict], search_query: str) -> List[Dict]:
        """Format the AI results into a simple list of products for rendering"""
        result_text = ai_result.strip()
        
        # Check if no products were found
        if "no matches found" in result_text.lower():
            return []
        
        # Extract SKUs from the result (one per line)
        matched_skus = [line.strip() for line in result_text.split('\n') if line.strip()]
        
        # Create inventory lookup by SKU
        inventory_map = {item['sku']: item for item in inventory}
        
        # Build matched products list in the order returned by AI
        matched_products = []
        for sku in matched_skus:
            if sku in inventory_map:
                item = inventory_map[sku]
                # Get image URL - handle both possible field names from database
                image_url = item.get('product_image_url') or item.get('product_imagae_url', '')
                rate = float(item.get('rate', 0.0))
                discount = float(item.get('discount', 0.0))
                
                # Calculate final price after discount
                final_price = rate * (1 - discount / 100) if rate > 0 else 0.0
                
                matched_products.append({
                    "sku": item['sku'],
                    "title": item['product_title'],
                    "image_url": image_url,
                    "description": item['product_description'],
                    "rate": round(rate, 2),
                    "discount": round(discount, 2),
                    "final_price": round(final_price, 2),
                    "quantity": item['quantity'],
                    "store_id": item['store_id'],
                    "store_name": item['store_name'],
                    "store_type": item['store_type'],
                    "store_address": item['store_address']
                })
        
        return matched_products
    
    def close(self):
        """Close database connection"""
        self.db_ops.close()


# Example usage
if __name__ == "__main__":
    # Initialize the agent
    agent = ProductSearchAgent()
    
    # Example search queries
    search_queries = [
        "I need a laptop for gaming",
        "Looking for organic vegetables",
        "Winter jacket for cold weather",
        "Something that doesn't exist in inventory"
    ]
    
    for query in search_queries:
        print(f"\n{'='*80}")
        print(f"Searching for: {query}")
        print(f"{'='*80}\n")
        
        products = agent.search_products(query)
        
        if products:
            print(f"\nFound {len(products)} product(s):")
            for idx, product in enumerate(products, 1):
                print(f"\n{idx}. {product['title']}")
                print(f"   SKU: {product['sku']}")
                print(f"   Image: {product['image_url'] if product['image_url'] else 'No image'}")
                print(f"   Price: ${product['rate']} (Discount: {product['discount']}%)")
                print(f"   Final Price: ${product['final_price']}")
                print(f"   Description: {product['description']}")
                print(f"   Quantity: {product['quantity']}")
                print(f"   Store: {product['store_name']} ({product['store_type']})")
                print(f"   Location: {product['store_address']}")
        else:
            print("\n0 products found")
        
        print(f"\n{'='*80}\n")
    
    # Close the connection
    agent.close()
