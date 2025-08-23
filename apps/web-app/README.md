# Agent CV - Web Application

The main web application for Agent CV's AI-powered career acceleration platform. Built with Next.js 15, T3 Stack, and modern React patterns, providing intelligent job matching, automated CV optimization with OCR processing, career analytics, and personal microsite management.

## 🎯 Features

### 🚀 **Core Career Intelligence**
- **Smart Dashboard**: Real-time career analytics and job application tracking
- **AI CV Builder**: Intelligent resume generation tailored for each job application
- **Template Gallery**: Professional CV templates across industries with live previews
- **Job Matching**: AI-powered job fit scoring and skill gap analysis
- **OCR Resume Processing**: Automatic profile population from uploaded PDF resumes

### 👤 **Profile Management**
- **Comprehensive Profile Setup**: Education, work experience, skills, and certifications
- **Multi-step Wizard**: Guided profile creation with validation and progress tracking
- **Profile Analytics**: Track profile completeness and optimization suggestions

### 🌐 **Personal Microsite**
- **Custom Subdomain**: Professional website with personalized URL
- **SEO Optimization**: Enhanced discoverability and professional presence
- **Portfolio Showcase**: Dynamic content generation from profile data
- **Visitor Analytics**: Track engagement and professional network growth

### 🔒 **Authentication & Security**
- **NextAuth.js Integration**: Secure authentication with multiple providers
- **JWT Token Management**: Stateless authentication with the backend API
- **Protected Routes**: Role-based access control and middleware protection

## 🏗️ Architecture

### Tech Stack
- **Next.js 15** - App Router with React Server Components
- **React 19** - Latest React with concurrent features
- **T3 Stack** - Type-safe full-stack development
- **tRPC** - End-to-end typesafe APIs
- **Prisma** - Type-safe database ORM with migrations
- **NextAuth.js** - Authentication and session management
- **Tailwind CSS 4** - Utility-first styling with shadcn/ui components
- **TypeScript** - Full type safety across the application

### Application Structure
```bash
src/
├── app/                    # Next.js App Router
│   ├── (marketing)/       # Landing, about, pricing pages
│   ├── auth/              # Sign in/up pages
│   ├── dashboard/         # Main application dashboard
│   ├── templates/         # CV template gallery
│   ├── builder/           # AI CV builder interface
│   ├── profile/           # User profile management
│   └── api/               # API routes and webhooks
├── server/                # tRPC server setup
│   ├── api/              # tRPC routers and procedures
│   ├── auth/             # Authentication configuration
│   └── db.ts             # Database connection
├── components/           # Shared React components
├── lib/                  # Utility functions and configurations
└── styles/               # Global styles and Tailwind config
```

### Route Organization

**Marketing Routes** (Public):
- `/` - Landing page with features and pricing
- `/about` - Company information and mission
- `/pricing` - Subscription plans and pricing

**Application Routes** (Protected):
- `/dashboard` - Main application hub with analytics
- `/templates` - Browse and select CV templates  
- `/builder` - AI-powered CV creation and editing
- `/profile` - Profile setup and management
- `/profile/setup` - Multi-step profile onboarding

**Authentication Routes**:
- `/auth/signin` - User login
- `/auth/signup` - User registration

## 🚀 Development Setup

### Prerequisites
- Node.js 18+ and pnpm 8+
- Access to the backend API (see [backend README](../../backend/README.md))

### Quick Start

1. **Navigate to web app directory**:
   ```bash
   cd apps/web-app
   ```

2. **Install dependencies**:
   ```bash
   pnpm install
   ```

3. **Environment setup**:
   ```bash
   cp .env.example .env.local
   ```

4. **Configure environment variables**:
   ```env
   # Database
   DATABASE_URL="file:./db.sqlite"
   
   # NextAuth.js
   NEXTAUTH_SECRET="your-nextauth-secret-key"
   NEXTAUTH_URL="http://localhost:3000"
   
   # Backend API
   BACKEND_URL="http://localhost:8000"
   BACKEND_API_TOKEN="your-backend-api-token"
   ```

5. **Database setup**:
   ```bash
   pnpm db:generate  # Generate Prisma client and run migrations
   pnpm db:seed     # Seed with initial data
   ```

6. **Start development server**:
   ```bash
   pnpm dev
   ```

The application will be available at http://localhost:3000

## 🛠️ Development Commands

### Core Development
```bash
pnpm dev                    # Start development server with Turbo
pnpm build                  # Build for production
pnpm start                  # Start production server
pnpm preview               # Build and start in preview mode
```

### Database Management
```bash
pnpm db:generate           # Generate Prisma client and apply migrations
pnpm db:migrate            # Deploy migrations to production database
pnpm db:push              # Push schema changes directly (development only)
pnpm db:studio            # Open Prisma Studio database GUI
pnpm db:seed              # Seed database with initial data
pnpm db:seed-templates    # Seed CV templates data
```

### Code Quality & Testing
```bash
pnpm lint                  # Run ESLint
pnpm lint:fix             # Fix ESLint issues automatically
pnpm typecheck            # TypeScript type checking
pnpm format:check         # Check code formatting
pnpm format:write         # Format code with Prettier

# Testing
pnpm test                 # Run all tests
pnpm test:ui              # Run tests with Vitest UI
pnpm test:run            # Run tests once
pnpm test:coverage       # Generate coverage report
pnpm test:unit           # Run unit tests
pnpm test:integration    # Run integration tests
pnpm test:components     # Run component tests
pnpm test:e2e            # Run end-to-end tests with Playwright
pnpm test:e2e:ui         # Run E2E tests with UI
pnpm test:all            # Run comprehensive test suite
```

## 🧪 Testing Strategy

### Test Types
- **Unit Tests** (`*.test.ts`) - Test individual functions and utilities
- **Component Tests** (`*.test.tsx`) - Test React components in isolation
- **Integration Tests** - Test tRPC API routes and database operations
- **End-to-End Tests** (`tests/e2e/`) - Full user journey testing with Playwright

### Test Configuration
- **Vitest** - Fast unit and integration testing
- **Testing Library** - Component testing with user-centric queries
- **MSW** - Mock Service Worker for API mocking
- **Playwright** - Cross-browser E2E testing

### Running Specific Tests
```bash
# Run tests by pattern
pnpm test profile                    # Tests matching "profile"
pnpm test src/server                # Server-side tests

# Run tests with specific options  
pnpm test --watch                   # Watch mode
pnpm test --coverage               # With coverage report
pnpm test --reporter=verbose      # Detailed output
```

## 🗄️ Database

### Schema Management
The web app uses **Prisma** as the single source of truth for database schema:

1. **Edit schema**: `prisma/schema.prisma`
2. **Generate migrations**: `pnpm db:generate`
3. **Deploy to production**: `pnpm db:migrate`

### Key Models
- **User** - User accounts and authentication
- **Profile** - User profile data and career information (includes resume file metadata)
- **ResumeTemplate** - CV templates with metadata
- **UserResume** - User-generated resumes
- **JobApplication** - Job application tracking
- **Education** - Education entries with institutions and dates
- **WorkExperience** - Work history with companies and positions
- **Skill** - Skills with categories and proficiency levels
- **Certification** - Professional certifications and credentials

## 📁 File Storage

### S3-Compatible Storage
The application supports file uploads (resume storage) using any S3-compatible storage service:

**Quick Setup with Tigris (Recommended for Vercel)**
- [Tigris](https://www.tigrisdata.com/) provides fast, S3-compatible storage optimized for Vercel deployments
- Global CDN distribution with zero egress fees
- Simple setup: Create bucket → Get credentials → Deploy

**Environment Configuration:**
```env
# For Tigris (recommended)
AWS_S3_ENDPOINT="https://fly.storage.tigris.dev"
AWS_REGION="auto"

# For AWS S3
AWS_S3_ENDPOINT=""  # Leave empty for standard AWS
AWS_REGION="us-east-1"  # Your AWS region

# For other S3-compatible services (MinIO, DigitalOcean Spaces, etc.)
AWS_S3_ENDPOINT="https://your-service-endpoint"
AWS_REGION="your-region"
```

**Features:**
- Secure file uploads with validation (PDF, DOC, DOCX)
- Signed URLs for secure file access
- Automatic file organization by user
- Integration with resume OCR processing

## 🎨 UI/UX Design

### Design System
- **shadcn/ui** - High-quality, accessible component library
- **Tailwind CSS** - Utility-first styling with custom design tokens
- **Lucide Icons** - Consistent iconography
- **Next Themes** - Dark/light mode support
- **Geist Font** - Modern typography

### Component Architecture
- **Reusable Components** - Built with Radix UI primitives
- **Type-safe Props** - Full TypeScript integration
- **Accessible by Default** - WCAG compliance built-in
- **Theme Consistency** - Design tokens and CSS variables

## 🔧 Configuration

### Environment Variables
```env
# Required
DATABASE_URL=""              # SQLite/PostgreSQL connection string
NEXTAUTH_SECRET=""           # Authentication secret key
NEXTAUTH_URL=""              # Application base URL

# Backend Integration
BACKEND_URL=""               # Backend API base URL
BACKEND_API_TOKEN=""         # API authentication token

# File Storage (S3-Compatible)
AWS_ACCESS_KEY_ID=""         # S3 or S3-compatible access key
AWS_SECRET_ACCESS_KEY=""     # S3 or S3-compatible secret key
AWS_S3_BUCKET_NAME=""        # Storage bucket name
AWS_S3_ENDPOINT=""           # S3 endpoint URL
AWS_REGION=""                # Storage region

# Optional
NEXT_PUBLIC_APP_URL=""       # Public app URL for client-side
```

### Next.js Configuration
- **App Router** - Using Next.js 13+ app directory
- **Server Components** - Optimized rendering strategy
- **Static Export** - Support for static site generation
- **Middleware** - Authentication and route protection

## 📦 Deployment

### Vercel (Recommended)
1. Connect repository to Vercel
2. Set environment variables in dashboard
3. Deploy automatically on push to main branch

### Docker
```bash
# Build production image
docker build -t agent-cv-web .

# Run with environment file
docker run -p 3000:3000 --env-file .env.local agent-cv-web
```

### Static Export
```bash
# Build static site
pnpm build

# Serve locally
pnpm start
```

## 🤝 Contributing

### Code Standards
- Follow the existing file structure and naming conventions
- Use TypeScript for all new code
- Write tests for new features
- Follow the shadcn/ui component patterns
- Use tRPC for all API calls

### Development Workflow
1. Create feature branch from `main`
2. Implement feature with tests
3. Run quality checks: `pnpm lint && pnpm typecheck && pnpm test`
4. Create pull request with detailed description

### Commit Convention
```bash
feat(web): add profile management wizard
fix(auth): resolve session timeout issue  
docs(readme): update deployment instructions
```

## 📚 Resources

### Documentation
- [Next.js Documentation](https://nextjs.org/docs)
- [T3 Stack Documentation](https://create.t3.gg/)
- [tRPC Documentation](https://trpc.io/)
- [Prisma Documentation](https://prisma.io/docs)
- [shadcn/ui Documentation](https://ui.shadcn.com/)

### Project-Specific Guides
- [Backend API Documentation](../../backend/README.md)
- [Browser Extension Documentation](../webext/README.md)
- [Architecture Documentation](../../docs/architecture.md)
