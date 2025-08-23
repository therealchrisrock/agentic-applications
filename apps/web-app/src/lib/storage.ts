import { S3Client, PutObjectCommand, GetObjectCommand, DeleteObjectCommand } from "@aws-sdk/client-s3";
import { getSignedUrl } from "@aws-sdk/s3-request-presigner";
import { env } from "~/env";

// Initialize S3 client (supports AWS S3, Tigris, and other S3-compatible services)
const s3Client = new S3Client({
  endpoint: env.AWS_S3_ENDPOINT,
  region: env.AWS_REGION,
  credentials: {
    accessKeyId: env.AWS_ACCESS_KEY_ID,
    secretAccessKey: env.AWS_SECRET_ACCESS_KEY,
  },
  forcePathStyle: true, // Required for S3-compatible services like Tigris
});

export interface FileUploadResult {
  url: string;
  key: string;
  fileName: string;
  fileSize: number;
  contentType: string;
}

export interface FileMetadata {
  fileName: string;
  contentType: string;
  fileSize: number;
  userId: string;
}

/**
 * Generate a unique file key for S3 storage
 */
function generateFileKey(userId: string, fileName: string): string {
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
  const randomId = Math.random().toString(36).substring(2, 15);
  const fileExtension = fileName.split('.').pop();
  return `resumes/${userId}/${timestamp}-${randomId}.${fileExtension}`;
}

/**
 * Upload a file to S3
 */
export async function uploadFileToS3(
  fileBuffer: Buffer,
  metadata: FileMetadata
): Promise<FileUploadResult> {
  const key = generateFileKey(metadata.userId, metadata.fileName);

  const command = new PutObjectCommand({
    Bucket: env.AWS_S3_BUCKET_NAME,
    Key: key,
    Body: fileBuffer,
    ContentType: metadata.contentType,
    ContentLength: metadata.fileSize,
    Metadata: {
      originalName: metadata.fileName,
      userId: metadata.userId,
      uploadedAt: new Date().toISOString(),
    },
    // Set appropriate cache control
    CacheControl: 'max-age=31536000', // 1 year
  });

  await s3Client.send(command);

  // Construct the S3-compatible URL
  const url = `${env.AWS_S3_ENDPOINT}/${env.AWS_S3_BUCKET_NAME}/${key}`;

  return {
    url,
    key,
    fileName: metadata.fileName,
    fileSize: metadata.fileSize,
    contentType: metadata.contentType,
  };
}

/**
 * Generate a signed URL for secure file access
 */
export async function getSignedUrlForFile(key: string, expiresIn = 3600): Promise<string> {
  const command = new GetObjectCommand({
    Bucket: env.AWS_S3_BUCKET_NAME,
    Key: key,
  });

  return await getSignedUrl(s3Client, command, { expiresIn });
}

/**
 * Delete a file from S3
 */
export async function deleteFileFromS3(key: string): Promise<void> {
  const command = new DeleteObjectCommand({
    Bucket: env.AWS_S3_BUCKET_NAME,
    Key: key,
  });

  await s3Client.send(command);
}

/**
 * Check if file exists in S3
 */
export async function fileExistsInS3(key: string): Promise<boolean> {
  try {
    const command = new GetObjectCommand({
      Bucket: env.AWS_S3_BUCKET_NAME,
      Key: key,
    });
    
    await s3Client.send(command);
    return true;
  } catch (error) {
    return false;
  }
}

/**
 * Extract key from S3-compatible URL
 */
export function extractKeyFromS3Url(url: string): string | null {
  // Handle both AWS S3 and S3-compatible services like Tigris
  const tigrisMatch = url.match(/fly\.storage\.tigris\.dev\/[^\/]+\/(.+)$/);
  if (tigrisMatch) return tigrisMatch[1];
  
  const awsMatch = url.match(/amazonaws\.com\/(.+)$/);
  if (awsMatch) return awsMatch[1];
  
  // Generic S3-compatible pattern
  const genericMatch = url.match(/[^\/]+\/[^\/]+\/(.+)$/);
  return genericMatch ? genericMatch[1] : null;
}

/**
 * Validate file type for resume uploads
 */
export function validateResumeFile(file: File): { valid: boolean; error?: string } {
  const allowedTypes = [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
  ];
  
  const maxSize = 10 * 1024 * 1024; // 10MB
  
  if (!allowedTypes.includes(file.type)) {
    return {
      valid: false,
      error: 'File type not supported. Please upload a PDF, DOC, or DOCX file.'
    };
  }
  
  if (file.size > maxSize) {
    return {
      valid: false,
      error: 'File size too large. Please upload a file smaller than 10MB.'
    };
  }
  
  return { valid: true };
}