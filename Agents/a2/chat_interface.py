"""
Interactive Chat Interface for Customer Support Agent
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from customer_support_agent import CustomerSupportAgent

def print_banner():
    """Print welcome banner"""
    print("\n" + "="*80)
    print(" "*20 + "CUSTOMER SUPPORT CHAT")
    print(" "*15 + "Post-Purchase Support Only")
    print("="*80)
    print("\nI can help you with:")
    print("  • Order Tracking")
    print("  • Cancellation Requests")
    print("  • Return Requests")
    print("  • Refund Inquiries")
    print("\nNote: I can only assist with POST-PURCHASE queries.")
    print("For shopping and browsing, please use the product search.\n")
    print("="*80)

def main():
    """Run interactive chat interface"""
    print_banner()
    
    # Initialize agent
    try:
        agent = CustomerSupportAgent()
        print("\n✓ Customer Support Agent initialized\n")
    except Exception as e:
        print(f"\n✗ Error initializing agent: {e}")
        return
    
    # Get user information
    user_id = input("Enter your User ID (or press Enter to skip): ").strip()
    if not user_id:
        user_id = None
    
    print("\n" + "-"*80)
    print("Chat started! Type 'quit' or 'exit' to end the conversation.")
    print("Type 'reset' to start a new conversation.")
    print("Type 'orders' to see your orders (if User ID provided).")
    print("-"*80 + "\n")
    
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Check for commands
            if user_input.lower() in ['quit', 'exit']:
                print("\n👋 Thank you for contacting customer support. Have a great day!")
                break
            
            if user_input.lower() == 'reset':
                agent.reset_conversation()
                print("\n✓ Conversation reset. How can I help you today?\n")
                continue
            
            if user_input.lower() == 'orders' and user_id:
                orders = agent.get_user_orders(user_id)
                if orders:
                    print(f"\n📦 Your Orders ({len(orders)}):")
                    for order in orders:
                        print(f"\n  Order ID: {order['order_id']}")
                        print(f"  Product: {order['product_title']}")
                        print(f"  Status: {order['status'].upper()}")
                        print(f"  Location: {order['current_location']}")
                        print(f"  Tracking: {order['tracking_number']}")
                else:
                    print("\n📦 No orders found for your account.")
                print()
                continue
            
            # Extract order ID if mentioned in message
            order_id = None
            words = user_input.split()
            for word in words:
                if word.startswith('ORDER-'):
                    order_id = word.rstrip('.,!?')
                    break
            
            # Get agent response
            print("\nAgent: ", end="", flush=True)
            response = agent.chat(user_input, user_id=user_id, order_id=order_id)
            print(response)
            print()
            
        except KeyboardInterrupt:
            print("\n\nChat interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\n✗ Error: {e}\n")

if __name__ == "__main__":
    main()
