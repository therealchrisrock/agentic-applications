# Architecture Overview

## Monorepo Structure
- **apps/web**: Next.js T3 stack (TypeScript, Tailwind, tRPC, Prisma, NextAuth)
- **apps/extension**: WXT browser extension
- **backend**: FastAPI with DDD architecture
- **packages**: Shared UI, types, and configuration

## Key Patterns
- Domain-Driven Design in backend
- Repository pattern for data access
- Event-driven architecture
- Command/Query separation
- Type-safe APIs with tRPC
