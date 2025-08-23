# Agent CV - Backend

Backend API for Agent CV, the complete AI-powered career acceleration platform. Built with FastAPI and Domain-Driven Design (DDD), providing intelligent job analysis, CV optimization, personal microsite management, career analytics, and automated application services.

## 🏗️ Architecture Overview

This backend follows **Domain-Driven Design (DDD)** principles with **Command Query Responsibility Segregation (CQRS)** patterns, organized into three bounded contexts:

- **👤 User Domain**: User management, authentication, and profile handling
- **📄 CV Domain**: CV creation, templates, AI optimization, and ATS scoring  
- **💼 Job Domain**: Real-time job analysis, matching algorithms, and career intelligence
- **🌐 Microsite Domain**: Personal website generation, subdomain management, and analytics

### Core Technologies
- **FastAPI** - Modern, fast web framework with automatic API documentation
- **SQLAlchemy 2.0** - Async ORM with declarative models
- **Alembic** - Database migrations and schema management
- **LangChain + Anthropic Claude** - AI services for resume generation and analysis
- **Pydantic** - Data validation and settings management
- **UV** - Fast Python package manager and virtual environment tool

## 🚀 Quick Start

### Prerequisites
- Python 3.11+ 
- UV package manager

### 1. Install UV (if not already installed)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# Or on macOS: brew install uv
```

### 2. Clone and Setup
```bash
cd backend
uv sync --group dev  # Creates virtual environment and installs all dependencies
```

### 3. Environment Configuration
Create a `.env` file in the backend directory:
```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/agent_cv
DATABASE_ECHO=false

# Authentication (generate a secure secret key)
SECRET_KEY=your-super-secret-key-here-use-openssl-rand-hex-32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI Services (Anthropic Claude is the default provider)
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your-anthropic-api-key-here
OPENAI_API_KEY=sk-your-openai-api-key-here  # Optional, only needed if using OpenAI
LANGCHAIN_TRACING_V2=false
LANGCHAIN_API_KEY=your-langchain-api-key-here

# Application
DEBUG=true
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

### 4. Database Setup
```bash
# Run database migrations
uv run alembic upgrade head
```

### 5. Start Development Server
```bash
# Using the dev script (recommended)
uv run python scripts/dev.py dev

# Or directly with uvicorn
uv run uvicorn src.api.main:app --reload --port 8000 --host 0.0.0.0
```

The API will be available at:
- **API Base**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)

## 📁 Project Structure

```text
backend/
├── src/                          # Application source code
│   ├── api/                      # FastAPI application layer
│   │   ├── middleware/           # Authentication, error handling, CORS
│   │   ├── v1/                   # API version 1 routes
│   │   │   ├── ai/              # AI services endpoints
│   │   │   ├── jobs/            # Job-related endpoints
│   │   │   ├── resumes/         # Resume management endpoints
│   │   │   └── templates/       # Template endpoints
│   │   ├── dependencies.py      # FastAPI dependency injection
│   │   └── main.py              # FastAPI application factory
│   │
│   ├── config/                   # Application configuration
│   │   ├── database.py          # Database connection and session management
│   │   ├── logging.py           # Logging configuration
│   │   └── settings.py          # Environment variables and app settings
│   │
│   ├── shared/                   # Shared kernel (DDD building blocks)
│   │   ├── domain/              # Domain building blocks
│   │   │   ├── base_entity.py   # Base entity with ID and timestamps
│   │   │   ├── base_aggregate_root.py # Aggregate root with domain events
│   │   │   ├── domain_event.py  # Domain event base class
│   │   │   ├── value_object.py  # Immutable value objects
│   │   │   ├── exceptions.py    # Domain-specific exceptions
│   │   │   └── specification.py # Business rule specifications
│   │   ├── application/         # CQRS application layer
│   │   │   ├── base_command.py  # Command pattern base
│   │   │   ├── base_query.py    # Query pattern base
│   │   │   ├── command_bus.py   # Command dispatching
│   │   │   └── query_bus.py     # Query dispatching
│   │   └── infrastructure/      # Infrastructure concerns
│   │       ├── base_repository.py # Repository pattern base
│   │       ├── unit_of_work.py  # Unit of Work pattern
│   │       └── event_dispatcher.py # Domain event dispatching
│   │
│   └── domains/                  # Bounded contexts
│       ├── user/                # User domain
│       │   ├── domain/          # User aggregate, entities, value objects
│       │   ├── application/     # Commands, queries, handlers, DTOs
│       │   └── infrastructure/  # Repositories, models, external services
│       ├── resume/              # Resume domain
│       │   ├── domain/          # Resume aggregate, templates, content
│       │   ├── application/     # Resume commands and queries
│       │   └── infrastructure/  # AI services, storage, repositories
│       └── job/                 # Job domain
│           ├── domain/          # Job aggregate, applications, matching
│           ├── application/     # Job analysis and application commands
│           └── infrastructure/  # External job APIs, matching algorithms
│
├── tests/                        # Comprehensive test suite
│   ├── unit/                    # Unit tests for domain logic
│   │   ├── api/                 # API layer tests
│   │   ├── config/              # Configuration tests
│   │   ├── domains/             # Domain-specific tests
│   │   └── shared/              # Shared kernel tests
│   ├── integration/             # Integration tests
│   │   ├── api/                 # API endpoint tests
│   │   └── repositories/        # Database integration tests
│   ├── conftest.py              # Pytest configuration and fixtures
│   ├── test_fixtures.py         # Test utilities and mock objects
│   └── test_helpers.py          # Test helper functions
│
├── alembic/                      # Database migrations
│   ├── versions/                # Migration files
│   └── env.py                   # Alembic configuration
│
├── scripts/                      # Development automation
│   └── dev.py                   # Development command runner
│
├── pyproject.toml               # Project configuration and dependencies
├── uv.lock                      # UV lock file for reproducible builds
├── alembic.ini                  # Alembic configuration
└── README.md                    # This file
```

## 🛠️ Development Commands

### Using the Development Script (Recommended)
The `scripts/dev.py` provides convenient commands for common development tasks:

```bash
# Development server
uv run python scripts/dev.py dev

# Testing
uv run python scripts/dev.py test                    # Run all tests
uv run python scripts/dev.py test-unit              # Run unit tests only
uv run python scripts/dev.py test-integration       # Run integration tests only
uv run python scripts/dev.py test-coverage          # Run tests with coverage report
uv run python scripts/dev.py test-watch             # Run tests in watch mode

# Code quality
uv run python scripts/dev.py lint                   # Run linting (flake8 + mypy)
uv run python scripts/dev.py format                 # Format code (black + isort)
uv run python scripts/dev.py format-check           # Check formatting without changes

# Dependencies
uv run python scripts/dev.py install               # Install production dependencies
uv run python scripts/dev.py install-dev           # Install with dev dependencies
```

### Direct UV Commands
You can also run commands directly with UV:

```bash
# Testing
uv run pytest                                       # Run all tests
uv run pytest tests/unit/                          # Run unit tests
uv run pytest tests/integration/                   # Run integration tests
uv run pytest --cov=src --cov-report=html          # Coverage report

# Code formatting and linting
uv run black src tests                              # Format code
uv run isort src tests                              # Sort imports
uv run flake8 src tests                             # Code linting
uv run mypy src                                     # Type checking

# Development server
uv run uvicorn src.api.main:app --reload --port 8000

# Database operations
uv run alembic upgrade head                         # Apply migrations
uv run alembic revision --autogenerate -m "description"  # Create migration
```

### Package Management
```bash
uv add package-name                                 # Add production dependency
uv add package-name --group dev                     # Add development dependency
uv remove package-name                              # Remove dependency
uv sync                                             # Sync dependencies with lock file
uv sync --group dev                                 # Include dev dependencies
```

## 🧪 Testing

The project includes comprehensive testing with **312+ test cases** covering:

- **Unit Tests**: Domain logic, value objects, entities, services
- **Integration Tests**: API endpoints, database operations, external services
- **Test Fixtures**: Mock objects, test data builders, async fixtures

### Test Organization
- `tests/unit/` - Fast, isolated unit tests for business logic
- `tests/integration/` - Slower tests that verify component integration
- `tests/conftest.py` - Shared test configuration and fixtures
- `tests/test_fixtures.py` - Test utilities and mock implementations

### Running Specific Tests
```bash
# Run tests by marker
uv run pytest -m unit                              # Unit tests only
uv run pytest -m integration                       # Integration tests only

# Run tests by path
uv run pytest tests/unit/domains/user/             # User domain tests
uv run pytest tests/integration/api/               # API integration tests

# Run with verbose output
uv run pytest -v                                   # Verbose output
uv run pytest -s                                   # Show print statements
```

## 🗄️ Database

### Migrations
```bash
# Create a new migration
uv run alembic revision --autogenerate -m "Add user table"

# Apply migrations
uv run alembic upgrade head

# Rollback migration
uv run alembic downgrade -1

# Check current migration status
uv run alembic current

# View migration history
uv run alembic history
```

### Database URLs
- **Development**: `postgresql+asyncpg://user:pass@localhost/dbname`
- **Testing**: `sqlite+aiosqlite:///:memory:` (configured in tests)
- **Production**: Configure with your production database credentials

## 🤖 AI Services Integration

The backend integrates with several AI services for intelligent resume features:

- **Anthropic Claude**: Primary AI provider for CV content generation and analysis
- **OpenAI GPT Models**: Alternative AI provider for CV optimization
- **LangChain**: AI workflow orchestration and prompt management
- **OCR Processing**: Resume text extraction and structured data parsing
- **Custom AI Agents**: Job matching, skills analysis, and career recommendations

### Required API Keys
- `ANTHROPIC_API_KEY`: Anthropic Claude API access (recommended)
- `OPENAI_API_KEY`: OpenAI API access for GPT models (optional)
- `LANGCHAIN_API_KEY`: LangChain tracing and monitoring (optional)

## 📚 API Documentation

When the server is running, comprehensive API documentation is available:

- **Swagger UI**: http://localhost:8000/docs
  - Interactive documentation with request/response examples
  - Test API endpoints directly from the browser
  
- **ReDoc**: http://localhost:8000/redoc  
  - Clean, printable API documentation
  - Better for reference and sharing

### API Structure
- `GET /health` - Health check endpoint
- `POST /api/v1/auth/` - Authentication endpoints
- `GET|POST /api/v1/profiles/` - User profile management
- `POST /api/v1/profiles/ocr/` - OCR resume processing endpoints
- `GET|POST /api/v1/resumes/` - CV management
- `GET|POST /api/v1/jobs/` - Job application management
- `POST /api/v1/ai/` - AI-powered services (generation, analysis, personalization)

## 🔧 Configuration

### Environment Variables
All configuration is handled through environment variables defined in `src/config/settings.py`:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | ✅ | - | PostgreSQL connection string |
| `SECRET_KEY` | ✅ | - | JWT signing secret (use secure random key) |
| `LLM_PROVIDER` | ✅ | "anthropic" | AI provider (anthropic or openai) |
| `ANTHROPIC_API_KEY` | ⚠️ | None | Anthropic Claude API key for AI features |
| `OPENAI_API_KEY` | ❌ | None | OpenAI API key (optional, for alternative AI provider) |
| `DEBUG` | ❌ | false | Enable debug mode and verbose logging |
| `CORS_ORIGINS` | ❌ | "*" | Allowed CORS origins (comma-separated) |
| `DATABASE_ECHO` | ❌ | false | Enable SQLAlchemy query logging |
| `ALGORITHM` | ❌ | "HS256" | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | ❌ | 30 | JWT token expiration time |

### Generating Secure Keys
```bash
# Generate a secure secret key
openssl rand -hex 32

# Or using Python
python -c "import secrets; print(secrets.token_hex(32))"
```

## 🐳 Docker Support

A Dockerfile is included for containerized deployment:

```bash
# Build the image
docker build -t agent-cv-backend .

# Run the container
docker run -p 8000:8000 --env-file .env agent-cv-backend
```

## 🤝 Contributing

1. Follow the existing code structure and DDD patterns
2. Write tests for new features (aim for >80% coverage)
3. Use the provided dev scripts for formatting and linting
4. Follow conventional commit messages
5. Update documentation for new features

### Code Style
- **Black** for code formatting (88 character line length)
- **isort** for import sorting
- **flake8** for linting
- **mypy** for type checking
- **pytest** for testing

Run `uv run python scripts/dev.py format` before committing to ensure consistent formatting.
