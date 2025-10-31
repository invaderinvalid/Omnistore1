"""
Customer Support Agent (a2) - Post-Purchase Support
Handles order tracking, cancellations, returns, and refunds
"""
from openai import OpenAI
from typing import List, Dict, Optional
import os
from dotenv import load_dotenv
from datetime import datetime
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
load_dotenv()

class CustomerSupportAgent:
    """Post-purchase customer support agent for order tracking, cancellations, and returns"""
    
    def __init__(self):
        """Initialize the customer support agent"""
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-4"
        self.orders = self._load_orders()
        self.conversation_history = []
    
    def _load_orders(self) -> Dict:
        """Load order data from deliverydemo.txt"""
        orders = {}
        try:
            file_path = os.path.join(os.path.dirname(__file__), 'deliverydemo.txt')
            with open(file_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '|' in line:
                        parts = line.split('|')
                        if len(parts) == 9:
                            order_id = parts[0]
                            orders[order_id] = {
                                'order_id': parts[0],
                                'user_id': parts[1],
                                'sku': parts[2],
                                'product_title': parts[3],
                                'quantity': int(parts[4]),
                                'order_date': parts[5],
                                'status': parts[6],
                                'current_location': parts[7],
                                'tracking_number': parts[8]
                            }
            print(f"✓ Loaded {len(orders)} orders from delivery data")
            return orders
        except Exception as e:
            print(f"⚠ Error loading orders: {e}")
            return {}
    
    def get_order_info(self, order_id: str) -> Optional[Dict]:
        """Get order information by order ID"""
        return self.orders.get(order_id)
    
    def get_user_orders(self, user_id: str) -> List[Dict]:
        """Get all orders for a specific user"""
        return [order for order in self.orders.values() if order['user_id'] == user_id]
    
    def check_cancellation_eligibility(self, order_id: str) -> Dict:
        """Check if an order can be cancelled"""
        order = self.get_order_info(order_id)
        if not order:
            return {
                'eligible': False,
                'reason': 'Order not found',
                'action': None
            }
        
        status = order['status']
        
        if status == 'in_warehouse':
            return {
                'eligible': True,
                'reason': 'Order is still in warehouse and has not been dispatched',
                'action': 'cancellation',
                'refund_eligible': True
            }
        elif status == 'in_transit':
            return {
                'eligible': False,
                'reason': 'Order has left the warehouse and is in transit',
                'action': 'return_after_delivery',
                'refund_eligible': False
            }
        elif status == 'delivered':
            return {
                'eligible': False,
                'reason': 'Order has been delivered',
                'action': 'return',
                'refund_eligible': False
            }
        else:
            return {
                'eligible': False,
                'reason': 'Unknown order status',
                'action': None
            }
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the AI agent"""
        return """You are a helpful customer support agent for an e-commerce platform. 
        
IMPORTANT RESTRICTIONS:
- You can ONLY handle POST-PURCHASE queries (orders already placed)
- You CANNOT help with:
  * Product browsing or recommendations
  * Pre-purchase questions
  * New orders or shopping
  * Account creation
  
YOUR CAPABILITIES:
1. Order Tracking - Check order status and location
2. Cancellation Requests - Process cancellations (if eligible)
3. Return Requests - Initiate returns for delivered items
4. Refund Inquiries - Handle refund-related questions

CANCELLATION POLICY:
- IN WAREHOUSE: Can be cancelled immediately with full refund
- IN TRANSIT: Cannot be cancelled, must wait for delivery then return
- DELIVERED: Cannot be cancelled, can only be returned

REFUND POLICY:
- Cancellations (in warehouse): Immediate refund initiation
- Returns: User must wait for executive assistance
- When user asks for refund processing, tell them: "Please wait while I connect you with a customer service executive who will assist you with the refund process."

Always be polite, professional, and helpful. If a user asks about pre-purchase queries, 
politely redirect them: "I can only assist with post-purchase queries. For product browsing 
and purchase assistance, please use our shopping interface."

Format responses clearly with order details, status, and available actions."""
    
    def _format_order_context(self, order: Dict) -> str:
        """Format order information for AI context"""
        return f"""
Order Details:
- Order ID: {order['order_id']}
- Product: {order['product_title']} (SKU: {order['sku']})
- Quantity: {order['quantity']}
- Order Date: {order['order_date']}
- Status: {order['status'].upper()}
- Current Location: {order['current_location']}
- Tracking Number: {order['tracking_number']}
"""
    
    def chat(self, user_message: str, user_id: str = None, order_id: str = None) -> str:
        """
        Process user message and return AI response
        
        Args:
            user_message: User's question or request
            user_id: Optional user ID to fetch their orders
            order_id: Optional order ID for specific order queries
            
        Returns:
            AI response as string
        """
        # Build context based on provided information
        context = ""
        
        if order_id:
            order = self.get_order_info(order_id)
            if order:
                context += self._format_order_context(order)
                eligibility = self.check_cancellation_eligibility(order_id)
                context += f"\nCancellation Eligibility: {eligibility}\n"
        
        if user_id:
            user_orders = self.get_user_orders(user_id)
            if user_orders and not order_id:
                context += f"\nUser has {len(user_orders)} order(s):\n"
                for order in user_orders[:5]:  # Show up to 5 orders
                    context += f"- {order['order_id']}: {order['product_title']} ({order['status']})\n"
        
        # Add user message to conversation history
        self.conversation_history.append({
            'role': 'user',
            'content': user_message + (f"\n\n{context}" if context else "")
        })
        
        # Call OpenAI API
        try:
            messages = [
                {'role': 'system', 'content': self._get_system_prompt()}
            ] + self.conversation_history
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # Add AI response to conversation history
            self.conversation_history.append({
                'role': 'assistant',
                'content': ai_response
            })
            
            return ai_response
            
        except Exception as e:
            return f"I apologize, but I'm experiencing technical difficulties. Please try again. Error: {str(e)}"
    
    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []
    
    def get_conversation_history(self) -> List[Dict]:
        """Get the conversation history"""
        return self.conversation_history


# Example usage
if __name__ == "__main__":
    print("="*80)
    print("CUSTOMER SUPPORT AGENT - POST-PURCHASE SUPPORT")
    print("="*80)
    
    agent = CustomerSupportAgent()
    
    # Example conversations
    print("\n" + "="*80)
    print("Example 1: Order Tracking")
    print("="*80)
    
    response = agent.chat(
        "Hi, I want to check the status of my order ORDER-001",
        user_id="1",
        order_id="ORDER-001"
    )
    print(f"\nAgent: {response}")
    
    print("\n" + "="*80)
    print("Example 2: Cancellation Request (Eligible)")
    print("="*80)
    
    agent.reset_conversation()
    response = agent.chat(
        "I need to cancel my order ORDER-001",
        user_id="1",
        order_id="ORDER-001"
    )
    print(f"\nAgent: {response}")
    
    print("\n" + "="*80)
    print("Example 3: Cancellation Request (Not Eligible - In Transit)")
    print("="*80)
    
    agent.reset_conversation()
    response = agent.chat(
        "Can I cancel my order ORDER-002?",
        user_id="1",
        order_id="ORDER-002"
    )
    print(f"\nAgent: {response}")
    
    print("\n" + "="*80)
    print("Example 4: Return Request (Delivered)")
    print("="*80)
    
    agent.reset_conversation()
    response = agent.chat(
        "I want to return my order ORDER-003",
        user_id="2",
        order_id="ORDER-003"
    )
    print(f"\nAgent: {response}")
    
    print("\n" + "="*80)
    print("Example 5: Refund Inquiry")
    print("="*80)
    
    response = agent.chat(
        "When will I get my refund?",
        user_id="2",
        order_id="ORDER-003"
    )
    print(f"\nAgent: {response}")
    
    print("\n" + "="*80)
    print("Example 6: Pre-Purchase Query (Should be rejected)")
    print("="*80)
    
    agent.reset_conversation()
    response = agent.chat(
        "What laptops do you have available?",
        user_id="1"
    )
    print(f"\nAgent: {response}")
    
    print("\n" + "="*80)
