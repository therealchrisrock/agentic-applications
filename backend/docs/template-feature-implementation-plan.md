# Template Feature Implementation Plan

## Overview
Complete the Template API and Backend Logic to enable resume template management with browsing, filtering, and selection capabilities.

## Current State
- ✅ Database models (ResumeTemplate) created
- ✅ Template aggregate root implemented
- ✅ SqlAlchemyTemplateRepository implemented with search functionality
- ✅ API endpoints fully integrated and working
- ✅ Query handlers fully implemented (GetTemplatesQuery, GetTemplateByIdQuery, etc.)
- ✅ Template DTOs created (TemplateDto, TemplatePreviewDto)
- ⚠️ Template seeding script exists but needs completion and execution
- ⚠️ Tests structure created but need implementation
- ❌ Template preview generation endpoint not implemented
- ❌ Template categories endpoint not implemented

## Implementation Tasks

### 1. Template Query Handlers
**Location**: `src/domains/template/application/queries/`

#### GetTemplatesQuery
- Input: category filter, search term, pagination
- Output: List of template DTOs with metadata
- Features:
  - Filter by category (tech, creative, business, academic)
  - Search by name or description
  - Pagination support
  - Sort by usage count or creation date

#### GetTemplateByIdQuery
- Input: template_id
- Output: Complete template DTO with blocks
- Features:
  - Full template details including blocks
  - Usage statistics
  - Validation of template existence

### 2. Template Command Handlers
**Location**: `src/domains/template/application/handlers/`

#### TemplateQueryHandler
- Implements GetTemplates with filtering logic
- Implements GetTemplateById
- Handles template preview generation
- Manages template validation

### 3. Template API Endpoints
**Location**: `src/api/v1/templates/`

#### Endpoints to Implement:
```text
GET /api/v1/templates - List all templates with filtering
GET /api/v1/templates/{id} - Get specific template
GET /api/v1/templates/categories - Get available categories
POST /api/v1/templates/{id}/preview - Generate template preview
```

### 4. Template Seeding Script
**Location**: `scripts/seed_templates.py`

#### Sample Templates to Create:
1. **Software Engineer Template**
   - Clean, technical layout
   - Emphasis on skills and projects
   - GitHub integration friendly

2. **Marketing Manager Template**
   - Creative, modern design
   - Focus on achievements and metrics
   - Visual hierarchy for campaigns

3. **Graphic Designer Template**
   - Portfolio-focused layout
   - Visual elements prominent
   - Creative section arrangements

4. **Academic Researcher Template**
   - Publication-focused
   - Education emphasis
   - Research projects section

5. **Business Analyst Template**
   - Data-driven layout
   - Metrics and KPIs focused
   - Professional formatting

### 5. Template Block Structure
```python
class TemplateBlock:
    id: str
    type: 'heading' | 'text' | 'list' | 'column' | 'separator'
    content: str | List[str] | List[TemplateBlock]
    styles: Dict[str, Any]
    metadata: Dict[str, Any]
    placeholder_key: Optional[str]  # Maps to profile data
```

### 6. Template Validation Rules
- Name: Required, max 100 chars
- Description: Required, max 500 chars
- Category: Must be valid enum value
- Blocks: At least one block required
- Global styles: Valid CSS properties only

## Testing Requirements

### Unit Tests
- Template query handler logic
- Template validation rules
- Block structure parsing
- Filter and search functionality

### Integration Tests
- API endpoint responses
- Database queries with filters
- Template seeding verification
- Error handling for invalid templates

## Success Criteria
- All template endpoints return correct data
- Filtering and search work efficiently
- Sample templates seed successfully
- Templates render with proper structure
- API performance under 500ms for list queries
- Individual template fetch under 200ms

## Dependencies
- Profile domain (for placeholder mapping)
- Database infrastructure (complete)
- Pydantic schemas (partial)

## Next Steps After Completion
1. Resume Generation Service (Feature 3)
2. Data Mapping Service (Profile → Template)
3. Frontend Template Gallery
