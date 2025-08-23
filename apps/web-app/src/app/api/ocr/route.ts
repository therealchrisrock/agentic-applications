import { NextRequest, NextResponse } from 'next/server';
import { auth } from '~/server/auth';
import { env } from '~/env';

export async function POST(request: NextRequest) {
  try {
    // Check authentication
    const session = await auth();
    if (!session?.user) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
    }

    // Get the uploaded file from FormData
    const formData = await request.formData();
    const file = formData.get('file') as File;

    if (!file) {
      return NextResponse.json({ error: 'No file uploaded' }, { status: 400 });
    }

    // Forward the request to the Python backend
    const backendFormData = new FormData();
    backendFormData.append('file', file);

    const backendResponse = await fetch(`${env.BACKEND_URL}/api/v1/profiles/ocr/process-resume`, {
      method: 'POST',
      body: backendFormData,
      headers: {
        'Authorization': `Bearer ${session.apiToken}`,
      },
    });

    const result = await backendResponse.json();

    if (!backendResponse.ok) {
      return NextResponse.json(
        { error: result.detail || 'Failed to process resume' },
        { status: backendResponse.status }
      );
    }

    return NextResponse.json(result);

  } catch (error) {
    console.error('OCR processing error:', error);
    
    const errorMessage = error instanceof Error ? error.message : 'Failed to process resume';
    
    return NextResponse.json(
      { error: errorMessage },
      { status: 500 }
    );
  }
}