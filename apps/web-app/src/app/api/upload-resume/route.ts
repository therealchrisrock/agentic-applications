import { NextRequest, NextResponse } from "next/server";
import { auth } from "~/server/auth";
import { uploadFileToS3, validateResumeFile, type FileUploadResult } from "~/lib/storage";
import { db } from "~/server/db";

export async function POST(request: NextRequest) {
  try {
    // Check authentication
    const session = await auth();
    
    if (!session?.user?.id) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    // Parse multipart form data
    const formData = await request.formData();
    const file = formData.get("file") as File;
    const saveForFutureUse = formData.get("saveForFutureUse") === "true";

    if (!file) {
      return NextResponse.json({ error: "No file provided" }, { status: 400 });
    }

    // Validate file
    const validation = validateResumeFile(file);
    if (!validation.valid) {
      return NextResponse.json({ error: validation.error }, { status: 400 });
    }

    // Convert file to buffer
    const bytes = await file.arrayBuffer();
    const buffer = Buffer.from(bytes);

    let uploadResult: FileUploadResult | null = null;

    // Only upload to storage if user wants to save for future use
    if (saveForFutureUse) {
      uploadResult = await uploadFileToS3(buffer, {
        fileName: file.name,
        contentType: file.type,
        fileSize: file.size,
        userId: session.user.id,
      });
    }

    // Process file with OCR (send to backend)
    // Create a proper File object from the buffer to maintain all metadata
    const ocrFile = new File([buffer], file.name, { 
      type: file.type || 'application/pdf',
      lastModified: Date.now()
    });
    
    const ocrFormData = new FormData();
    ocrFormData.append('file', ocrFile);

    // Check if API token exists
    if (!session.apiToken) {
      console.error("No API token in session for user:", session.user.id);
      throw new Error("Authentication token not available. Please sign out and sign in again.");
    }

    const backendUrl = process.env.BACKEND_URL || 'http://localhost:8000';
    const ocrEndpoint = `${backendUrl}/api/v1/profiles/ocr/process-resume`;

    const ocrResponse = await fetch(ocrEndpoint, {
      method: 'POST',
      body: ocrFormData,
      headers: {
        'Authorization': `Bearer ${session.apiToken}`,
      },
    });

    if (!ocrResponse.ok) {
      const errorText = await ocrResponse.text();
      console.error("OCR API error:", ocrResponse.status, errorText);
      
      // Try to parse as JSON for better error message
      let errorMessage = errorText;
      try {
        const errorJson = JSON.parse(errorText);
        errorMessage = errorJson.detail || errorJson.message || errorText;
      } catch {
        // Keep original error text if not JSON
      }
      throw new Error(`OCR processing failed: ${errorMessage}`);
    }

    const ocrData = await ocrResponse.json();

    // If saving for future use, update user profile with file metadata
    if (saveForFutureUse && uploadResult) {
      // Find or create user profile
      let profile = await db.userProfile.findUnique({
        where: { userId: session.user.id },
      });

      if (!profile) {
        profile = await db.userProfile.create({
          data: {
            userId: session.user.id,
            completionPercentage: 0,
            isCompleted: false,
          },
        });
      }

      // Update profile with resume file information
      await db.userProfile.update({
        where: { id: profile.id },
        data: {
          originalResumeUrl: uploadResult.url,
          originalResumeFilename: uploadResult.fileName,
          originalResumeSize: uploadResult.fileSize,
          originalResumeType: uploadResult.contentType,
          resumeUploadedAt: new Date(),
        },
      });
    }

    // Return the OCR data properly structured
    // The backend already returns { success: true, data: {...} }
    return NextResponse.json({
      success: ocrData.success || true,
      data: ocrData.data || ocrData, // Use ocrData.data if it exists, otherwise ocrData itself
      resumeSaved: saveForFutureUse,
      ...(uploadResult && { fileInfo: uploadResult }),
    });

  } catch (error) {
    console.error('Resume upload error:', error);
    
    return NextResponse.json(
      { 
        error: "Internal server error", 
        details: error instanceof Error ? error.message : "Unknown error"
      }, 
      { status: 500 }
    );
  }
}

export async function GET() {
  return NextResponse.json({ error: "Method not allowed" }, { status: 405 });
}