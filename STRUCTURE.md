# 📂 Project Structure - Separated Frontend & Backend

Your Fraud Detection System has been reorganized into cleanly separated frontend and backend folders.

## 📁 New Directory Structure

```
fraud-detection-system/
├── 📦 frontend/                    ← ALL FRONTEND CODE
│   ├── src/
│   │   ├── components/
│   │   │   ├── AnalysisResult.tsx
│   │   │   ├── AnalyticsDashboard.tsx
│   │   │   └── TransactionForm.tsx
│   │   ├── services/
│   │   │   ├── api.ts
│   │   │   └── gemini.ts
│   │   ├── lib/
│   │   │   └── utils.ts
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   ├── index.css
│   │   └── vite-env.d.ts
│   ├── public/                     ← Static assets
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── Dockerfile
│   ├── .gitignore
│   └── README.md                   ← Frontend documentation
│
├── 🔒 backend/                     ← ALL BACKEND CODE
│   ├── src/
│   │   ├── models/
│   │   │   └── transaction.py
│   │   ├── services/
│   │   │   ├── fraud_detection.py
│   │   │   ├── ml_fraud_service.py
│   │   │   └── anomaly_detection.py
│   │   └── routes/
│   │       ├── health.py
│   │       └── predictions.py
│   ├── config/
│   │   └── settings.py
│   ├── app.py                      ← Main Flask app
│   ├── models.py                   ← Database models
│   ├── fraud_detection.py
│   ├── ml_fraud_service.py
│   ├── ml_train_pipeline.py
│   ├── requirements.txt            ← Python dependencies
│   ├── .env.example               ← Environment template
│   ├── Dockerfile                 ← Backend container
│   ├── .gitignore
│   └── README.md                  ← Backend documentation
│
├── 🐳 docker-compose.yml          ← Orchestrates both services
├── 📄 STRUCTURE.md                ← This file
│
├── 📚 Documentation/
│   ├── DEPLOYMENT.md
│   ├── API_DOCUMENTATION.md
│   ├── ARCHITECTURE.md
│   └── ...
│
└── ⚙️  Configuration/
    ├── nginx.conf
    ├── .gitignore
    └── setup.py
```

---

## 🎯 Key New Folders

### 1. **frontend/** - React TypeScript Application
- React components & hooks
- TypeScript configuration
- Vite build setup
- Tailwind CSS styling
- API service client
- **Isolated**: No backend files here
- **Run**: `npm install && npm run dev`
- **Port**: 3000

### 2. **backend/** - Flask Python API
- Flask application
- Database models
- ML/AI services
- API routes
- Python dependencies
- **Isolated**: No frontend files here
- **Run**: `python app.py` or `gunicorn`
- **Port**: 5000

---

## 🚀 Running Both Services

### Option 1: Docker Compose (Recommended)
```bash
docker-compose up -d
```
- Starts both services in containers
- Isolated environments
- Easy configuration

### Option 2: Manual - Terminal 1 (Backend)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows
pip install -r requirements.txt
python app.py
```

### Option 3: Manual - Terminal 2 (Frontend)
```bash
cd frontend
npm install
npm run dev
```

---

## 📦 Dependencies

### Frontend (JavaScript/TypeScript)
Located in: `frontend/package.json`
- React 19
- Vite 6
- TypeScript
- Tailwind CSS
- Axios
- Chart.js

### Backend (Python)
Located in: `backend/requirements.txt`
- Flask 3.0
- scikit-learn
- TensorFlow & Keras
- Pandas & NumPy
- XGBoost
- Gunicorn

---

## 🔄 File Organization Benefits

### ✅ Advantages
1. **Clear Separation of Concerns**
   - Frontend devs work in `/frontend`
   - Backend devs work in `/backend`
   - No mixing of concerns

2. **Independent Development**
   - Can develop frontend without backend running
   - Can build backend separately
   - Different tech stacks don't interfere

3. **Easier Deployment**
   - Can deploy frontend to CDN/static hosting
   - Can deploy backend to API server
   - Container builds happen independently

4. **Team Collaboration**
   - Frontend team owns `frontend/`
   - Backend team owns `backend/`
   - Clear ownership & responsibility

5. **Simplified CI/CD**
   - Standard frontend build process
   - Standard backend build process
   - Parallel testing & deployment

---

## 🔧 Configuration Files

### Frontend
```
frontend/
├── package.json          ← npm dependencies & scripts
├── vite.config.ts       ← Build configuration
├── tsconfig.json        ← TypeScript settings
├── tailwind.config.js   ← CSS framework config
├── index.html           ← HTML entry point
├── Dockerfile           ← Container image
└── .env.local          ← Local environment (create this)
```

### Backend
```
backend/
├── requirements.txt     ← pip dependencies
├── app.py              ← Flask application
├── models.py           ← Database/ML models
├── .env               ← Environment variables (create this)
├── .env.example       ← Template
├── Dockerfile         ← Container image
└── config/            ← Configuration directory
```

---

## 📝 Environment Setup

### Frontend `.env.local`
```env
VITE_API_URL=http://localhost:5000/api
VITE_GEMINI_API_KEY=your-key-here
```

### Backend `.env`
```env
FLASK_ENV=production
FLASK_DEBUG=0
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///fraud_detection.db
CORS_ORIGINS=http://localhost:3000
```

---

## 🎨 Frontend Details

**Location**: `frontend/`

### Structure
```
frontend/src/
├── components/          # React components
├── services/           # API calls, external services
├── lib/               # Utilities & helpers
├── App.tsx            # Main component
└── main.tsx           # Entry point
```

### Development
```bash
cd frontend
npm run dev          # Start dev server (hot reload)
npm run build        # Production build
npm run type-check   # TypeScript check
npm run test         # Run tests
```

### Build Output
- **Output**: `frontend/dist/`
- **Size**: ~384 KB (gzipped)
- **Files**: HTML + optimized JS/CSS chunks

---

## 🔒 Backend Details

**Location**: `backend/`

### Structure
```
backend/
├── src/
│   ├── models/       # Data models
│   ├── services/     # Business logic
│   └── routes/       # API endpoints
├── config/          # Configuration
├── app.py           # Flask app
└── requirements.txt # Dependencies
```

### Development
```bash
cd backend
python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
python app.py              # Dev server
gunicorn app:app          # Production
```

### API Endpoints
- `GET /api/health` - Health check
- `POST /api/predict` - Fraud prediction
- `POST /api/explain` - Prediction with explanation

---

## 🐳 Docker Integration

### docker-compose.yml
```yaml
services:
  backend:
    build: ./backend
    ports:
      - "5000:5000"
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
```

### Commands
```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

## 📚 Documentation Location

- **Frontend Docs**: `frontend/README.md`
- **Backend Docs**: `backend/README.md`
- **Deployment Guide**: `DEPLOYMENT.md`
- **API Reference**: `API_DOCUMENTATION.md`
- **Architecture**: `ARCHITECTURE.md`

---

## ✅ Quick Start Checklist

- [ ] Clone/navigate to project
- [ ] Choose deployment method:
  - [ ] Docker Compose: `docker-compose up -d`
  - [ ] Manual: Run frontend & backend separately
- [ ] Create environment files (`.env.local` for frontend, `.env` for backend)
- [ ] Install dependencies:
  - [ ] Frontend: `cd frontend && npm install`
  - [ ] Backend: `cd backend && pip install -r requirements.txt`
- [ ] Start services:
  - [ ] Frontend: `npm run dev` (port 3000)
  - [ ] Backend: `python app.py` (port 5000)
- [ ] Test:
  - [ ] Frontend: http://localhost:3000
  - [ ] Backend: http://localhost:5000/api/health

---

## 🔗 Communication

### Frontend → Backend
- API Base URL: `http://localhost:5000/api`
- Configured in: `frontend/.env.local`
- Client: Axios HTTP library
- CORS: Configured in backend Flask

### Backend → Frontend (if needed)
- WebSocket support available
- Real-time alerts possible
- Socket.io configured

---

## 📊 Deployment Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────┐
│  Frontend   │◄------►│   Backend    │◄------►│Database│
│  (React)    │ HTTP   │   (Flask)    │SQL/API │ (DB)  │
│ Port 3000   │        │ Port 5000    │        │       │
└─────────────┘        └──────────────┘         └─────────┘
      ▲                        ▲
      │                        │
   Browser              Gunicorn/
   User                   WSGI
```

---

## 🚢 Deployment Options

### Local
```bash
docker-compose up -d
# or
# Terminal 1: python backend/app.py
# Terminal 2: npm run dev --prefix frontend
```

### Cloud (AWS/Azure/GCP)
- Deploy frontend to static hosting (S3 + CloudFront)
- Deploy backend to compute (EC2, App Service, Cloud Run)

### Docker Hub
```bash
docker build -t yourusername/fraud-frontend frontend/
docker build -t yourusername/fraud-backend backend/
docker push yourusername/fraud-frontend
docker push yourusername/fraud-backend
```

---

## 📝 Summary

**Your project is now organized as:**

✅ **frontend/** - React TypeScript UI
✅ **backend/** - Flask Python API
✅ **Separated dependencies** - No conflicts
✅ **Independent deployment** - Each service separate
✅ **Docker ready** - docker-compose orchestration
✅ **Production ready** - Both services optimized

---

**Created**: April 22, 2026
**Status**: Restructured & Organized ✅
**Next Step**: Run `docker-compose up -d` or start services manually
