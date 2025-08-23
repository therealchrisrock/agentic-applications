# OCR Resume Processing Feature

## Overview

The OCR (Optical Character Recognition) feature automatically extracts and structures resume data from uploaded PDF files during the welcome flow. This allows new users to quickly populate their profile by uploading an existing resume instead of manually entering all information.

**Architecture**: The feature uses a Python backend with LangChain for AI processing, with the Next.js frontend acting as a proxy to the backend API.

## Setup

### 1. Backend Environment Variables

Add your AI provider API key to the backend `.env`:

```bash
# For Anthropic (recommended)
LLM_PROVIDER="anthropic"
ANTHROPIC_API_KEY="your-anthropic-api-key-here"

# Or for OpenAI
LLM_PROVIDER="openai" 
OPENAI_API_KEY="your-openai-api-key-here"
```

### 2. Backend Dependencies

The Python backend includes these packages:

- `langchain` - LangChain framework
- `langchain-anthropic` - Anthropic provider for LangChain
- `langchain-openai` - OpenAI provider for LangChain  
- `pymupdf` - PDF text extraction
- `pydantic` - Data validation and parsing

## How It Works

### 1. File Upload

Users can upload PDF files in Step 2 of the welcome flow. The frontend validates file type and forwards the request to the backend.

### 2. Backend Processing  

The Python backend receives the file and:
- Validates file type and size
- Extracts text using PyMuPDF
- Processes the text with LangChain and AI models

### 3. AI Processing

The backend uses LangChain with structured prompts to:
- Parse personal information (name, email, phone, location, etc.)
- Extract work experience with dates and descriptions
- Identify education background
- Categorize skills by type (technical, soft, language)
- Find certifications and credentials

### 4. Data Population

The structured data is returned to the frontend and used to populate the user's profile through the `profile.populateFromOCR` tRPC mutation.

## API Endpoints

### Frontend: POST /api/ocr

Proxy endpoint that forwards requests to the backend.

### Backend: POST /api/v1/profiles/ocr/process-resume

Main OCR processing endpoint in the Python backend.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Headers: `Authorization: Bearer <jwt-token>`
- Body: File upload with key `file`

**Response:**
```json
{
  "success": true,
  "data": {
    "personal_info": {
      "full_name": "John Doe",
      "email": "john.doe@email.com",
      "phone_number": "(555) 123-4567",
      "location": "San Francisco, CA",
      "summary": "Experienced software engineer..."
    },
    "work_experience": [...],
    "education": [...],
    "skills": [...],
    "certifications": [...]
  },
  "metadata": {
    "filename": "resume.pdf",
    "user_id": "user-123"
  }
}
```

### Backend: GET /api/v1/profiles/ocr/health

Health check endpoint for OCR service.

## Database Integration

The `profile.populateFromOCR` mutation handles:

- Creating user profile if it doesn't exist
- Updating personal information
- Adding work experience entries
- Adding education entries  
- Adding skills with categories
- Adding certifications
- Calculating completion percentage

## Error Handling

The system handles various error cases:

- Invalid file types (only PDF supported currently)
- Empty or unreadable files
- AI processing failures
- Database save errors
- Missing API key configuration

## Future Enhancements

Potential improvements:

- Support for DOC/DOCX files (requires additional libraries)
- Batch processing of multiple resumes
- Resume format detection and optimization
- Confidence scoring for extracted data
- User review/edit interface before saving

## Usage in Welcome Flow

1. User uploads PDF file in Step 2
2. File is processed showing loading indicator
3. Success state shows extracted information summary
4. User proceeds through remaining steps
5. On completion, all data is saved to profile
6. User is redirected to dashboard with populated profile

## Testing

To test the OCR feature:

1. Set up Anthropic API key in environment
2. Run the development server
3. Sign up for a new account
4. Upload a PDF resume in the welcome flow
5. Verify data is extracted and saved correctly

Note: Without a valid Anthropic API key, the system will show an error message but users can still skip the upload step and proceed manually.
