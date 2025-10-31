# OmniStore AI - Complete System

Multi-agent AI system for e-commerce with product search and customer support capabilities.

## 🚀 Quick Start

### Option 1: One Command Start (Recommended)

```bash
# Start all backend services
python main.py
```

Then in another terminal:
```bash
# Start frontend
cd frontend/omnistore
npm install  # first time only
npm run dev
```

Open http://localhost:3000

### Option 2: Windows Batch Files

**For Backend:**
- Double-click `start_backend.bat`

**For Complete System:**
- Run `start_complete.ps1` in PowerShell (starts backend + frontend)

### Option 3: Manual Start

**Terminal 1 - Product Search Agent:**
```bash
cd Agents/a1
python api.py
```

**Terminal 2 - Customer Support Agent:**
```bash
cd Agents/a2
python api.py
```

**Terminal 3 - Orchestrator:**
```bash
cd orchestrator
python app.py
```

**Terminal 4 - Frontend:**
```bash
cd frontend/omnistore
npm run dev
```

## 📁 Project Structure

```
fd/
├── main.py                 # ⭐ Centralized backend launcher
├── start_backend.bat       # Windows batch file for backend
├── start_complete.ps1      # PowerShell script for full system
│
├── Agents/
│   ├── a1/                 # Product Search Agent
│   │   ├── api.py          # FastAPI endpoint (port 8000)
│   │   ├── product_search_agent.py
│   │   └── requirements.txt
│   │
│   └── a2/                 # Customer Support Agent
│       ├── api.py          # FastAPI endpoint (port 8001)
│       ├── customer_support_agent.py
│       └── requirements.txt
│
├── orchestrator/           # Central Hub
│   ├── app.py              # Main orchestrator (port 9000)
│   └── requirements.txt
│
├── frontend/
│   └── omnistore/          # Next.js Frontend
│       ├── app/
│       │   ├── page.tsx    # Main chat interface
│       │   └── layout.tsx
│       └── package.json
│
└── backend/                # Shared utilities
    ├── database.py
    └── database_ops.py
```

## 🌐 Service URLs

| Service | URL | Port | Documentation |
|---------|-----|------|---------------|
| **Frontend** | http://localhost:3000 | 3000 | Chat Interface |
| **Orchestrator** | http://localhost:9000 | 9000 | [API Docs](http://localhost:9000/docs) |
| **Backend API** | http://localhost:8002 | 8002 | [API Docs](http://localhost:8002/docs) |
| **Product Search (a1)** | http://localhost:8000 | 8000 | [API Docs](http://localhost:8000/docs) |
| **Customer Support (a2)** | http://localhost:8001 | 8001 | [API Docs](http://localhost:8001/docs) |

## 🔧 System Requirements

- **Python**: 3.8+
- **Node.js**: 18+
- **npm**: 9+

### Backend Dependencies
```bash
# Backend API
pip install -r backend/requirements.txt

# Product Search Agent
pip install -r Agents/a1/requirements.txt

# Customer Support Agent
pip install -r Agents/a2/requirements.txt

# Orchestrator
pip install -r orchestrator/requirements.txt
```

### Frontend Dependencies
```bash
cd frontend/omnistore
npm install
```

## 💡 Usage Examples

### Product Search
```
User: "Show me gaming laptops"
Agent: Returns product listings from inventory
```

### Order Tracking
```
User: "Track my order ORDER-001"
Agent: Returns order status and location
```

### Mixed Intent
The orchestrator automatically routes to the right agent based on intent detection.

## 🏗️ Architecture

```
┌─────────────────┐
│   Browser       │
│   (Next.js)     │
│   Port 3000     │
└────────┬────────┘
         │ HTTP
         ↓
┌─────────────────┐
│  Orchestrator   │
│  Intent Router  │
│  Port 9000      │
└────────┬────────┘
         │
    ┌────┴────────┐
    ↓             ↓
┌─────────┐  ┌──────────┐
│   a1    │  │    a2    │
│ Product │  │ Customer │
│ Search  │  │ Support  │
│ :8000   │  │  :8001   │
└─────┬───┘  └────┬─────┘
      │           │
      └─────┬─────┘
            ↓
    ┌──────────────┐
    │  Backend API │
    │ User & Orders│
    │    :8002     │
    └──────┬───────┘
           │
           ↓
    ┌─────────────┐
    │    MySQL    │
    │  Database   │
    └─────────────┘
```

## 🔍 Features

### Backend API (NEW!)
- User profile management
- Purchase history tracking
- User analytics & insights
- Purchase frequency analysis

### Product Search Agent (a1)
- Natural language product search
- Multi-store inventory
- SKU-based queries
- Category filtering

### Customer Support Agent (a2)
- Order tracking
- Cancellation requests
- Return processing
- Refund inquiries

### Orchestrator
- Automatic intent detection
- Request routing
- Unified chat interface
- Health monitoring

### Frontend
- Perplexity-style clean UI
- Real-time chat
- Inline product/order displays
- Dark mode support
- Responsive design

## 🛠️ Development

### Add a New Agent

1. Create agent directory: `Agents/a3/`
2. Implement agent with FastAPI
3. Add to `main.py` services list
4. Update orchestrator routing

### Modify Frontend

```bash
cd frontend/omnistore
# Edit app/page.tsx for UI changes
npm run dev  # Hot reload enabled
```

### Database Changes

Edit `backend/database.py` for schema changes.

## 📊 Health Checks

**Check All Services:**
```bash
curl http://localhost:9000/health
```

**Individual Services:**
```bash
curl http://localhost:8000/health  # a1
curl http://localhost:8001/health  # a2
```

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :9000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:9000 | xargs kill -9
```

### Services Won't Start
1. Check Python version: `python --version`
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Check for port conflicts

### Frontend Errors
1. Clear Next.js cache: `rm -rf .next`
2. Reinstall: `rm -rf node_modules && npm install`
3. Check orchestrator is running on port 9000

### CORS Issues
- Orchestrator has CORS enabled for localhost:3000
- For production, update `orchestrator/app.py` CORS settings

## 🔐 Environment Variables

Create `.env` files in each service directory:

**orchestrator/.env:**
```env
PRODUCT_SEARCH_URL=http://localhost:8000
CUSTOMER_SUPPORT_URL=http://localhost:8001
```

**Agents/a1/.env:**
```env
OPENAI_API_KEY=your_key_here
```

**Agents/a2/.env:**
```env
OPENAI_API_KEY=your_key_here
```

## 📝 API Examples

### Unified Chat (Orchestrator)
```bash
curl -X POST http://localhost:9000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show me laptops", "user_id": "123"}'
```

### Direct Product Search
```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "gaming laptop"}'
```

### Order Tracking
```bash
curl http://localhost:9000/order/ORDER-001
```

## 🚢 Deployment

### Backend (Docker)
```bash
# Coming soon
docker-compose up
```

### Frontend (Vercel)
```bash
cd frontend/omnistore
vercel deploy
```

## 📄 License

MIT License - Feel free to use for your projects!

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Submit pull request

## 📞 Support

- Check API docs: http://localhost:9000/docs
- Review agent READMEs in respective directories
- Check `SETUP.md` in frontend directory

---

**Made with ❤️ for OmniStore AI**
