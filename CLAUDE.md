# Database Schema Rules

## Source of Truth
- `apps/web-app/prisma/schema.prisma` is the ONLY source of truth for database schema
- NEVER modify Python models in backend directly
- ALWAYS update schema in Prisma first, then regenerate Python models

## Schema Changes Workflow
1. Make changes to `apps/web-app/prisma/schema.prisma`
2. Run: `python3 scripts/prisma_to_python.py apps/web-app/prisma/schema.prisma`
3. Review generated files in `apps/web-app/prisma/generated/`
4. Copy generated files to backend project

## Generated Files (READ-ONLY)
- `apps/web-app/prisma/generated/models.py` - SQLAlchemy models
- `apps/web-app/prisma/generated/schemas.py` - Pydantic schemas
- Any files in backend derived from these generators

## Commands
- Regenerate models: `python3 scripts/prisma_to_python.py apps/web-app/prisma/schema.prisma`

---

# Git Commit Convention

## Format
<type>(<scope>): <subject>

<body>

<footer>

## Rules
- Subject: Max 50 chars, imperative mood ("add" not "added"), no period
- Body: Wrap at 72 chars, explain what/why not how, blank line after subject
- Breaking changes: Add ! after type or BREAKING CHANGE: in footer

## Types
feat fix docs style refactor perf test build ci chore revert

## Scopes (Project-Specific)
web extension api ui types db auth editor resume template config

## Examples
```bash
# Good
feat(web): add template gallery
fix(editor): prevent block deletion on backspace
perf(api): implement response caching

# Good with body
feat(web): add resume template gallery

Implement browsing interface with:
- Grid layout with previews
- Category filtering
- Search with debouncing

Closes #123

# Breaking change
feat(api)!: change response format

BREAKING CHANGE: 'data' field renamed to 'content'
```

## Quick Reference
- Atomic commits (one logical change)
- Reference issues (#123)
- Present tense, imperative mood
- Explain what and why, not how
