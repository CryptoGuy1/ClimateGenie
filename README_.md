# 🌍 ClimateGenie

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/react-18.0+-61dafb.svg)](https://reactjs.org/)
[![GenAI for Good](https://img.shields.io/badge/GenAI%20for%20Good-Challenge-green.svg)](https://www.un.org/)

**AI-Powered Climate Adaptation Intelligence for Developing Nations**

Built for the [GenAI for Good Challenge](https://www.un.org/) by United Nations and IEEE

---

## 🎯 Overview

ClimateGenie democratizes access to complex climate science, adaptation strategies, and funding opportunities through intelligent AI agents powered by IBM Granite and Docling.

### Key Features

- 🤖 **Multi-Agent AI System**: Q&A, Adaptation Planning, Funding Matching, Translation
- 🌐 **10-Language Support**: English, Spanish, French, Arabic, Swahili, Hindi, Bengali, Portuguese, Chinese, Indonesian
- 📚 **Knowledge Base**: 500+ climate documents (IPCC, NAPs, funding guidelines)
- 💰 **Funding Search**: Match projects with 50+ funding sources
- 📋 **Adaptation Plans**: Generate comprehensive, evidence-based strategies
- 🔍 **RAG System**: Retrieval-Augmented Generation for accurate, cited responses

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- IBM Watsonx API key ([Get one here](https://cloud.ibm.com/watsonx))

### Installation

```bash
# Clone the repository
git clone https://github.com/cryptoguy1/climate-genie.git
cd climate-genie

# Backend setup
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Frontend setup
cd frontend
npm install
```

### Running the Application

```bash
# Terminal 1: Start backend API
cd src/api
uvicorn main:app --reload --port 8000

# Terminal 2: Start frontend
cd frontend
npm run dev
```

Visit: http://localhost:5173

API Docs: http://localhost:8000/docs

---

## 📖 Documentation

- **[Setup Guide](docs/QUICKSTART.md)** - Quick installation and configuration
- **[Architecture](docs/ARCHITECTURE.md)** - Technical system design
- **[API Documentation](http://localhost:8000/docs)** - Interactive API reference
- **[Frontend Guide](docs/FRONTEND_GUIDE.md)** - React implementation details
- **[Implementation Plan](docs/IMPLEMENTATION_PLAN.md)** - Development roadmap

---

## 🏗️ Architecture

```
┌─────────────────────────────────┐
│     React Frontend (Vite)      │
│   - Chat Interface              │
│   - Planning Wizard             │
│   - Funding Search              │
└───────────┬─────────────────────┘
            │ REST API
┌───────────▼─────────────────────┐
│      FastAPI Backend            │
│   - Agent Orchestration         │
│   - Authentication              │
└───────────┬─────────────────────┘
            │
┌───────────▼─────────────────────┐
│   Multi-Agent System (Granite)  │
│  ┌─────┐ ┌─────┐ ┌─────────┐   │
│  │ Q&A │ │Plan │ │ Funding │   │
│  └─────┘ └─────┘ └─────────┘   │
└───────────┬─────────────────────┘
            │
┌───────────▼─────────────────────┐
│  Vector Store + RAG (ChromaDB)  │
│  - Granite Embeddings           │
│  - Semantic Search              │
└───────────┬─────────────────────┘
            │
┌───────────▼─────────────────────┐
│   Document Processing           │
│   - Docling PDF Extraction      │
│   - Intelligent Chunking        │
└─────────────────────────────────┘
```

---

## 🎨 Screenshots

### Home Page
![Home Page](docs/images/home.png)

### Chat Interface
![Chat](docs/images/chat.png)

### Adaptation Planning
![Planning](docs/images/planning.png)

---

## 🌐 Supported Languages

| Language | Code | Native Name |
|----------|------|-------------|
| English | en | English |
| Spanish | es | Español |
| French | fr | Français |
| Arabic | ar | العربية |
| Swahili | sw | Kiswahili |
| Hindi | hi | हिन्दी |
| Bengali | bn | বাংলা |
| Portuguese | pt | Português |
| Chinese | zh | 中文 |
| Indonesian | id | Bahasa Indonesia |

---

## 📊 Use Cases

### 1. Smallholder Farmers
**Challenge**: Need drought-resistant crop varieties in local language  
**Solution**: Ask questions in Bengali, get evidence-based recommendations with implementation guidance

### 2. NGOs & Community Organizations
**Challenge**: Finding funding for climate adaptation projects  
**Solution**: Submit project description, receive matched funding opportunities with eligibility guidance

### 3. Government Policymakers
**Challenge**: Developing national adaptation strategies  
**Solution**: Generate comprehensive, evidence-based adaptation plans tailored to regional vulnerabilities

---

## 🧪 Testing

```bash
# Backend tests
pytest tests/ -v

# Frontend tests
cd frontend
npm test

# API health check
curl http://localhost:8000/health
```

---

## 🚀 Deployment

### Backend (Railway/Render)
```bash
# Push to GitHub
git push origin main

# Deploy to Railway
railway up

# Or deploy to Render
# Connect your GitHub repo in Render dashboard
```

### Frontend (Vercel)
```bash
cd frontend
npm run build
vercel deploy --prod
```

---

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. **Add Climate Documents**: Expand the knowledge base
2. **Improve Translations**: Enhance language support
3. **Report Bugs**: Open issues with detailed descriptions
4. **Feature Requests**: Suggest new capabilities
5. **Code Contributions**: Fork, develop, and submit PRs

### Development Setup

```bash
# Fork the repository
# Clone your fork
git clone https://github.com/yourusername/climate-genie.git

# Create a branch
git checkout -b feature/your-feature-name

# Make changes and commit
git add .
git commit -m "feat: add new feature"

# Push and create PR
git push origin feature/your-feature-name
```

### Commit Message Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation changes
- `style:` Code style changes (formatting)
- `refactor:` Code refactoring
- `test:` Test additions or changes
- `chore:` Build process or auxiliary tool changes

---

## 📄 License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **UN & IEEE**: GenAI for Good Challenge organizers
- **IBM**: Granite models and Watsonx platform
- **Docling Team**: Advanced document processing toolkit
- **Climate Research Community**: IPCC, UNFCCC, and all contributors to climate adaptation knowledge

---

## 📞 Contact

**Benjamin Nweke**  
PhD Candidate, Energy & Petroleum Engineering  
University of Wyoming

- GitHub: [@yourusername](https://github.com/cryptoguy1)
- LinkedIn: [Your LinkedIn](https://linkedin.com/in/benjamin-c-nweke)
- Email: bnweke@uwyo.edu

---

## 🌟 Star History

If you find this project useful, please consider giving it a ⭐!

---

## 📈 Roadmap

### Phase 1: Foundation (Complete ✅)
- [x] Multi-agent AI system
- [x] Document processing pipeline
- [x] Vector store and RAG
- [x] 10-language support
- [x] Web application

### Phase 2: Enhancement (Q1 2026)
- [ ] Mobile application
- [ ] Offline capability
- [ ] 50+ language support
- [ ] Community contribution platform
- [ ] Integration with national climate frameworks

### Phase 3: Scale (Q2-Q4 2026)
- [ ] Partnerships with UN agencies
- [ ] Regional deployment
- [ ] Advanced analytics dashboard
- [ ] Climate finance tracking
- [ ] Policy recommendation engine

---

**Built with ❤️ for the planet and vulnerable communities**

*Making climate adaptation intelligence accessible to every nation*
