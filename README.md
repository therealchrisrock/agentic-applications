# Agentic Resume Builder

An AI-powered resume builder application with a modern full-stack architecture, featuring a Next.js web app, browser extension, and FastAPI backend with Domain-Driven Design (DDD).

## Architecture

This is a monorepo containing:

- **Web App** (`apps/web-app`) - Next.js 15 with T3 Stack (tRPC, Prisma, NextAuth.js, Tailwind CSS)
- **Browser Extension** (`apps/webext`) - WXT-based browser extension for job analysis
- **Backend API** (`backend`) - FastAPI with DDD/CQRS architecture, SQLAlchemy, and LangChain
- **Shared Packages** (`packages/`) - Reusable UI components and utilities

## Features

- 🤖 **AI-Powered Resume Generation** - Uses LangChain and OpenAI for intelligent content creation
- 👤 **User Profile Management** - Comprehensive profile setup with education, experience, and skills
- 📄 **Resume Templates** - Multiple professional templates with gallery browsing
- 🌐 **Browser Extension** - Job analysis and quick application features
- 🔐 **Authentication** - Secure JWT-based auth with NextAuth.js
- 📱 **Responsive Design** - Modern UI with shadcn/ui components
- 🧪 **Testing** - Unit, integration, and E2E tests with Vitest and Playwright

## Prerequisites

- **Node.js** 18+ and **pnpm** 8+
- **Python** 3.11+ with **uv** package manager
- **Git** for version control

## Quick Start

### 1. Clone and Install Dependencies

```bash
git clone <repository-url>
cd agentic-applications

# Install all dependencies
pnpm install
cd backend && uv sync && cd ..
```

### 2. Environment Setup

Copy environment files and configure:

```bash
# Web app environment
cp apps/web-app/.env.example apps/web-app/.env.local

# Backend environment  
cp backend/.env.example backend/.env
```

**Required environment variables:**

**Web App (`.env.local`):**
```env
DATABASE_URL="file:./db.sqlite"
NEXTAUTH_SECRET="your-secret-key-here"
NEXTAUTH_URL="http://localhost:3000"
BACKEND_URL="http://localhost:8000"
```

**Backend (`.env`):**
```env
DATABASE_URL="sqlite:///./backend/test.db"
SECRET_KEY="your-secret-key-here"
OPENAI_API_KEY="your-openai-api-key"
DEBUG=true
CORS_ORIGINS="http://localhost:3000"
```

### 3. Database Setup

```bash
# Setup web app database
cd apps/web-app
pnpm db:generate
pnpm db:seed
cd ../..
```

### 4. Start Development Servers

```bash
# Start all development servers
pnpm dev

# Or start individually:
# Web app: cd apps/web-app && pnpm dev
# Extension: cd apps/webext && pnpm dev  
# Backend: cd backend && uv run python src/api/main.py
```

Access the applications:
- **Web App**: http://localhost:3000
- **Backend API**: http://localhost:8000 (docs at `/docs`)
- **Extension**: Load in browser dev mode

## Development

### Project Structure

```text
agentic-applications/
├── apps/
│   ├── web-app/           # Next.js web application
│   │   ├── src/app/       # App router pages
│   │   ├── src/server/    # tRPC API routes
│   │   └── prisma/        # Database schema and migrations
│   └── webext/            # Browser extension
│       ├── entrypoints/   # Extension entry points
│       └── components/    # React components
├── backend/               # FastAPI backend
│   ├── src/
│   │   ├── api/          # API endpoints
│   │   ├── domains/      # Domain logic (DDD)
│   │   └── shared/       # Shared infrastructure
│   └── tests/            # Backend tests
├── packages/             # Shared packages
│   └── ui/              # Shared UI components
└── scripts/             # Build and utility scripts
```

### Available Scripts

**Root level:**
```bash
pnpm dev          # Start all dev servers
pnpm build        # Build all apps
pnpm lint         # Lint all packages
pnpm type-check   # Type check all packages
pnpm test         # Run all tests
```

**Web app specific:**
```bash
cd apps/web-app
pnpm dev          # Start Next.js dev server
pnpm build        # Build for production
pnpm test         # Run tests
pnpm db:studio    # Open Prisma Studio
pnpm db:seed      # Seed database
```

**Backend specific:**
```bash
cd backend
uv run python src/api/main.py    # Start FastAPI server
uv run python -m pytest          # Run tests
uv run black src/                 # Format code
uv run mypy src/                  # Type checking
```

### Database Management

The project uses **Prisma** as the single source of truth for the database schema:

1. **Make schema changes** in `apps/web-app/prisma/schema.prisma`
2. **Generate Python models** for the backend:
   ```bash
   uv run python scripts/prisma_to_python.py apps/web-app/prisma/schema.prisma
   ```
3. **Apply migrations**:
   ```bash
   cd apps/web-app && pnpm db:generate
   ```

### Testing

```bash
# Web app tests
cd apps/web-app
pnpm test              # Unit tests
pnpm test:e2e          # End-to-end tests
pnpm test:coverage     # Coverage report

# Backend tests  
cd backend
uv run python -m pytest tests/unit/        # Unit tests
uv run python -m pytest tests/integration/ # Integration tests
uv run python -m pytest --cov=src         # Coverage report
```

### Code Quality

The project enforces code quality through:

- **ESLint** and **Prettier** for JavaScript/TypeScript
- **Black**, **isort**, and **mypy** for Python
- **Pre-commit hooks** for automated checks
- **Turbo** for efficient monorepo task running

```bash
# Format all code
pnpm format

# Lint and fix issues
pnpm lint:fix

# Type check everything
pnpm type-check
```

## Deployment

### Web App (Vercel)

1. Connect repository to Vercel
2. Set environment variables in Vercel dashboard
3. Deploy automatically on push to main

### Backend (Docker)

```bash
cd backend
docker build -t agentic-resume-backend .
docker run -p 8000:8000 agentic-resume-backend
```

### Browser Extension

```bash
cd apps/webext
pnpm build
pnpm zip  # Creates distributable zip file
```

## API Documentation

- **FastAPI Docs**: http://localhost:8000/docs
- **tRPC API**: Auto-generated TypeScript client
- **Database Schema**: See `apps/web-app/prisma/schema.prisma`

## Contributing

1. **Create a feature branch** from `main`
2. **Follow the commit convention** (see `CLAUDE.md`)
3. **Add tests** for new features
4. **Run quality checks**: `pnpm lint && pnpm type-check`
5. **Create a pull request**

### Commit Convention

```bash
feat(web): add template gallery
fix(api): resolve authentication issue
docs(readme): update installation steps
```

## Troubleshooting

### Common Issues

**Database connection errors:**
- Ensure DATABASE_URL is correct in both web app and backend
- Run database migrations: `cd apps/web-app && pnpm db:generate`

**API authentication failures:**
- Verify SECRET_KEY matches between frontend and backend
- Check NEXTAUTH_SECRET is set in web app environment

**Build failures:**
- Clear node_modules: `pnpm clean && pnpm install`
- Regenerate Prisma client: `cd apps/web-app && pnpm postinstall`

**Extension not loading:**
- Ensure WXT development server is running: `cd apps/webext && pnpm dev`
- Check browser extension developer mode is enabled

### Getting Help

- Check the `/docs` directory for detailed architecture documentation
- Review test files for usage examples
- Open an issue for bugs or feature requests

## License

MIT License - see LICENSE file for details.
