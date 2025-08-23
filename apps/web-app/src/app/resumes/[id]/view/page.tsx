"use client";

import { useParams } from "next/navigation";
import { formatDistanceToNow } from "date-fns";

import {
  Badge,
  Card,
  CardContent,
} from "@agentic-applications/ui";
import { Alert, AlertDescription } from "~/components/ui/alert";
import { FileText, Calendar, User, Sparkles } from "lucide-react";

import { api } from "~/trpc/react";
import LexicalResumeEditor from "~/components/editor/LexicalResumeEditor";

export default function PublicResumeViewPage() {
  const params = useParams();
  const resumeId = params.id as string;

  // Fetch resume data (this would need to be public endpoint in real implementation)
  const { 
    data: resume, 
    isLoading, 
    error 
  } = api.resume.getById.useQuery({ id: resumeId });

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 p-4">
        <div className="max-w-4xl mx-auto space-y-4">
          <div className="h-20 bg-white rounded-lg animate-pulse"></div>
          <div className="h-96 bg-white rounded-lg animate-pulse"></div>
        </div>
      </div>
    );
  }

  if (error || !resume) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Card className="max-w-md">
          <CardContent className="p-6 text-center">
            <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-600 mb-2">
              Resume Not Available
            </h3>
            <p className="text-gray-500">
              This resume is not available for public viewing or the link may have expired.
            </p>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <div className="text-center">
            <h1 className="text-2xl font-bold text-gray-900 mb-2">
              {resume.title}
            </h1>
            <div className="flex items-center justify-center gap-4 text-sm text-gray-500">
              <div className="flex items-center gap-1">
                <User className="w-4 h-4" />
                <span>Professional Resume</span>
              </div>
              <div className="flex items-center gap-1">
                <Calendar className="w-4 h-4" />
                <span>
                  Updated {formatDistanceToNow(new Date(resume.updatedAt), { addSuffix: true })}
                </span>
              </div>
              {resume.metadata?.aiEnhanced && (
                <Badge variant="outline" className="text-xs">
                  <Sparkles className="w-3 h-3 mr-1" />
                  AI Enhanced
                </Badge>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Resume Content */}
      <div className="max-w-4xl mx-auto p-6">
        <Card className="shadow-lg">
          <CardContent className="p-0">
            <LexicalResumeEditor
              resumeId={resumeId}
              initialContent={resume.content}
              templateStyles={`
                font-family: ${resume.template.globalStyles?.fontFamily || 'system-ui, -apple-system, sans-serif'};
                ${resume.template.globalStyles?.customCSS || ''}
              `}
              readOnly={true}
            />
          </CardContent>
        </Card>

        {/* Footer */}
        <div className="text-center mt-8 py-6 border-t border-gray-200">
          <p className="text-sm text-gray-500">
            This resume was created with{" "}
            <span className="font-medium text-gray-700">Agent CV</span> - 
            AI-Powered Resume Builder
          </p>
        </div>
      </div>
    </div>
  );
}