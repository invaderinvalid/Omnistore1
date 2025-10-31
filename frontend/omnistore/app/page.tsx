'use client';

import { useState, useRef, useEffect } from 'react';

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  agent?: string;
  data?: any;
  timestamp: Date;
}

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      content: input,
      role: 'user',
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await fetch('http://localhost:9000/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: input,
          user_id: '1',
          session_id: 'web-session-' + Date.now(),
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to get response');
      }

      const data = await response.json();

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: data.response,
        role: 'assistant',
        agent: data.agent,
        data: data.data,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error:', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: 'Sorry, I encountered an error. Please make sure the orchestrator is running on http://localhost:9000',
        role: 'assistant',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const renderProducts = (products: any[]) => {
    if (!products || products.length === 0) return null;
    
    return (
      <div className="mt-4 grid grid-cols-1 gap-3">
        {products.slice(0, 3).map((product, idx) => (
          <div key={idx} className="rounded-lg border border-zinc-200 dark:border-zinc-800 p-4 hover:border-zinc-300 dark:hover:border-zinc-700 transition-colors">
            <h4 className="font-medium text-sm mb-1">{product.product_title}</h4>
            <p className="text-xs text-zinc-600 dark:text-zinc-400">SKU: {product.sku}</p>
            <p className="text-xs text-zinc-600 dark:text-zinc-400">Store: {product.store_name}</p>
            {product.price && <p className="text-sm font-semibold mt-2">${product.price}</p>}
          </div>
        ))}
      </div>
    );
  };

  const renderOrderInfo = (orderInfo: any) => {
    if (!orderInfo) return null;
    
    return (
      <div className="mt-4 rounded-lg border border-zinc-200 dark:border-zinc-800 p-4">
        <h4 className="font-medium text-sm mb-2">Order Details</h4>
        <div className="space-y-1 text-xs">
          <p><span className="text-zinc-600 dark:text-zinc-400">Order ID:</span> {orderInfo.order_id}</p>
          <p><span className="text-zinc-600 dark:text-zinc-400">Status:</span> {orderInfo.status}</p>
          <p><span className="text-zinc-600 dark:text-zinc-400">Product:</span> {orderInfo.product_title}</p>
          <p><span className="text-zinc-600 dark:text-zinc-400">Location:</span> {orderInfo.current_location}</p>
        </div>
      </div>
    );
  };

  return (
    <div className="flex flex-col h-screen bg-white dark:bg-[#0a0a0a]">
      {/* Header */}
      <header className="border-b border-zinc-200 dark:border-zinc-800 bg-white/80 dark:bg-[#0a0a0a]/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-3xl mx-auto px-4 py-4">
          <h1 className="text-xl font-semibold text-zinc-900 dark:text-zinc-100">
            OmniStore AI
          </h1>
          <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5">
            Product search & customer support
          </p>
        </div>
      </header>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto">
        <div className="max-w-3xl mx-auto px-4 py-8">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center min-h-[50vh] text-center">
              <div className="w-16 h-16 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center mb-6">
                <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                </svg>
              </div>
              <h2 className="text-2xl font-semibold mb-2 text-zinc-900 dark:text-zinc-100">
                How can I help you today?
              </h2>
              <p className="text-zinc-600 dark:text-zinc-400 max-w-md">
                Search for products, track orders, or get help with returns and refunds
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-8 w-full max-w-xl">
                <button
                  onClick={() => setInput('Show me gaming laptops')}
                  className="text-left p-4 rounded-lg border border-zinc-200 dark:border-zinc-800 hover:border-zinc-300 dark:hover:border-zinc-700 transition-colors"
                >
                  <div className="text-sm font-medium mb-1">🎮 Gaming Laptops</div>
                  <div className="text-xs text-zinc-600 dark:text-zinc-400">Browse gaming products</div>
                </button>
                <button
                  onClick={() => setInput('Track my order ORDER-001')}
                  className="text-left p-4 rounded-lg border border-zinc-200 dark:border-zinc-800 hover:border-zinc-300 dark:hover:border-zinc-700 transition-colors"
                >
                  <div className="text-sm font-medium mb-1">📦 Track Order</div>
                  <div className="text-xs text-zinc-600 dark:text-zinc-400">Check order status</div>
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-6">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-[85%] ${
                      message.role === 'user'
                        ? 'bg-blue-600 text-white rounded-2xl rounded-tr-sm px-4 py-2.5'
                        : 'bg-zinc-100 dark:bg-zinc-900 rounded-2xl rounded-tl-sm px-4 py-3'
                    }`}
                  >
                    <p className={`text-sm leading-relaxed ${message.role === 'assistant' ? 'text-zinc-900 dark:text-zinc-100' : ''}`}>
                      {message.content}
                    </p>
                    {message.role === 'assistant' && message.agent && (
                      <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-2">
                        via {message.agent === 'product_search' ? '🔍 Product Search' : '💬 Customer Support'}
                      </p>
                    )}
                    {message.data?.products && renderProducts(message.data.products)}
                    {message.data?.order_info && renderOrderInfo(message.data.order_info)}
                  </div>
                </div>
              ))}
              {isLoading && (
                <div className="flex justify-start">
                  <div className="bg-zinc-100 dark:bg-zinc-900 rounded-2xl rounded-tl-sm px-4 py-3">
                    <div className="flex space-x-2">
                      <div className="w-2 h-2 bg-zinc-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                      <div className="w-2 h-2 bg-zinc-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                      <div className="w-2 h-2 bg-zinc-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>
      </div>

      {/* Input Area */}
      <div className="border-t border-zinc-200 dark:border-zinc-800 bg-white/80 dark:bg-[#0a0a0a]/80 backdrop-blur-sm sticky bottom-0">
        <div className="max-w-3xl mx-auto px-4 py-4">
          <form onSubmit={handleSubmit} className="relative">
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask anything about products or orders..."
              disabled={isLoading}
              className="w-full px-5 py-3.5 pr-12 rounded-full border border-zinc-300 dark:border-zinc-700 bg-white dark:bg-zinc-900 text-zinc-900 dark:text-zinc-100 placeholder-zinc-500 dark:placeholder-zinc-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:opacity-50 disabled:cursor-not-allowed transition-all text-sm"
            />
            <button
              type="submit"
              disabled={isLoading || !input.trim()}
              className="absolute right-2 top-1/2 -translate-y-1/2 w-9 h-9 rounded-full bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center transition-colors"
            >
              <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
