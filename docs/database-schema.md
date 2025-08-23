# Database Schema

## Primary Models
- User (authentication)
- UserProfile (professional data)
- ResumeTemplate (prebuilt templates)
- GeneratedResume (user-created resumes)
- JobApplication (job tracking)

## Schema Management
- Prisma: Source of truth for TypeScript side
- SQLAlchemy: Backend models for DDD patterns
- Migrations: Managed through Prisma
