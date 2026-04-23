# 🎨 Frontend - Fraud Detection System

Modern React TypeScript frontend for the Fraud Detection System (Calus).

## 📁 Directory Structure

```
frontend/
├── src/
│   ├── components/          # React components
│   │   ├── AnalysisResult.tsx
│   │   ├── AnalyticsDashboard.tsx
│   │   └── TransactionForm.tsx
│   ├── services/            # API services
│   │   ├── api.ts          # Backend API client
│   │   └── gemini.ts       # Gemini AI integration
│   ├── lib/                 # Utilities
│   │   └── utils.ts        # Helper functions
│   ├── App.tsx             # Main application component
│   ├── main.tsx            # Entry point
│   ├── index.css           # Global styles
│   └── vite-env.d.ts       # TypeScript definitions
├── public/                  # Static assets
├── index.html              # HTML entry point
├── package.json            # Dependencies & scripts
├── vite.config.ts          # Vite configuration
├── tsconfig.json           # TypeScript configuration
├── tailwind.config.js      # Tailwind CSS configuration
├── Dockerfile              # Docker container config
└── .gitignore              # Git ignore rules
```

## 🚀 Getting Started

### Prerequisites
- Node.js 18+
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## 📦 Available Scripts

```bash
# Development
npm run dev              # Start dev server (hot reload)

# Production
npm run build           # Build optimized production bundle
npm run preview         # Preview production build locally

# Quality
npm run lint            # Type check with TypeScript
npm run type-check      # Strict type checking
npm run test            # Run tests with Vitest

# Cleanup
npm run clean           # Remove dist folder
```

## 🔧 Configuration

### Environment Variables

Create `.env.local` for local development:

```env
VITE_API_URL=http://localhost:5000/api
VITE_GEMINI_API_KEY=your-api-key-here
```

### Project Settings

- **Framework**: React 19 with TypeScript
- **Build Tool**: Vite
- **UI Framework**: Tailwind CSS
- **State Management**: React Hooks
- **HTTP Client**: Axios
- **Charts**: Chart.js + Recharts
- **Icons**: Lucide React
- **Animations**: Motion (Framer Motion)

## 🎯 Key Features

- ✅ Real-time transaction analysis
- ✅ Explainable AI insights
- ✅ Interactive dashboards
- ✅ Transaction history tracking
- ✅ Fraud alerts & notifications
- ✅ Responsive design
- ✅ Dark mode optimized

## 🔗 API Integration

The frontend communicates with the Flask backend at:
- **Local**: `http://localhost:5000/api`
- **Production**: Configure via `VITE_API_URL`

Key API endpoints:
- `POST /api/predict` - Get fraud prediction
- `POST /api/explain` - Get explanation with prediction
- `GET /api/health` - Check backend health

## 🐳 Docker

Build and run with Docker:

```bash
# Build image
docker build -t fraud-detection-frontend .

# Run container
docker run -p 3000:3000 fraud-detection-frontend
```

## 📚 Dependencies

See `package.json` for complete list:
- React & React DOM
- TypeScript
- Vite
- Tailwind CSS
- Axios
- Chart.js
- Recharts
- Lucide React
- Motion

## 🚢 Deployment

### Production Build

```bash
npm run build
# Creates optimized dist/ folder
```

### Serve Production Build Locally

```bash
npm install -g serve
serve -s dist -l 3000
```

### Deploy to Cloud

Options:
1. **Static Hosting**: Netlify, Vercel, AWS S3 + CloudFront
2. **Container**: Docker Hub → Kubernetes, Docker Compose
3. **App Platform**: Azure App Service, Google Cloud Run

## 🔐 Security

- Environment variables for sensitive data
- CORS configured for backend communication
- Content Security Policy headers
- Input validation on all forms
- XSS protection enabled

## 📊 Performance

- Production bundle: ~384 KB (gzipped)
- Code splitting enabled
- Asset hashing for cache busting
- Tree-shaking for unused code removal
- Lazy loading for routes

## 🤝 Contributing

1. Create feature branch: `git checkout -b feature/name`
2. Make changes following conventions
3. Test thoroughly: `npm run test`
4. Type check: `npm run type-check`
5. Build locally: `npm run build`
6. Submit pull request

## 📖 Documentation

- [Vite Documentation](https://vitejs.dev/)
- [React Documentation](https://react.dev/)
- [Tailwind CSS](https://tailwindcss.com/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

## 📝 License

Apache License 2.0

---

**Created**: April 22, 2026  
**Status**: Production Ready
