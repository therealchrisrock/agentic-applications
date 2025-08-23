"use client";

import { useState, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { formatDistanceToNow } from "date-fns";

import {
  Button,
  Badge,
  Input,
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  Card,
  CardContent,
  Separator,
} from "@agentic-applications/ui";

// Import fallback components
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "~/components/ui/dropdown-menu";
import { Alert, AlertDescription } from "~/components/ui/alert";

// Simple DialogFooter component
const DialogFooter = ({ children }: { children: React.ReactNode }) => (
  <div className="flex flex-col-reverse sm:flex-row sm:justify-end sm:space-x-2 pt-6">
    {children}
  </div>
);
import {
  ArrowLeft,
  Edit3,
  Download,
  Share2,
  Copy,
  Trash2,
  MoreVertical,
  Save,
  Eye,
  EyeOff,
  Sparkles,
  FileText,
  Calendar,
  User,
  Settings,
  ExternalLink,
} from "lucide-react";

import { api } from "~/trpc/react";
import LexicalResumeEditor from "~/components/editor/LexicalResumeEditor";

export default function ResumeViewerPage() {
  const params = useParams();
  const router = useRouter();
  const resumeId = params.id as string;
  
  const [isEditing, setIsEditing] = useState(false);
  const [showDeleteDialog, setShowDeleteDialog] = useState(false);
  const [showShareDialog, setShowShareDialog] = useState(false);
  const [saveStatus, setSaveStatus] = useState<'saved' | 'saving' | 'error' | null>(null);
  const [resumeTitle, setResumeTitle] = useState("");

  // Fetch resume data
  const { 
    data: resume, 
    isLoading, 
    error,
    refetch 
  } = api.resume.getById.useQuery({ id: resumeId });

  // Update resume mutation
  const updateMutation = api.resume.update.useMutation({
    onSuccess: () => {
      setSaveStatus('saved');
      refetch();
      setTimeout(() => setSaveStatus(null), 2000);
    },
    onError: () => {
      setSaveStatus('error');
      setTimeout(() => setSaveStatus(null), 3000);
    },
  });

  // Delete mutation
  const deleteMutation = api.resume.delete.useMutation({
    onSuccess: () => {
      router.push('/resumes');
    },
  });

  // Duplicate mutation
  const duplicateMutation = api.resume.duplicate.useMutation({
    onSuccess: (data) => {
      router.push(`/resumes/${data.id}`);
    },
  });

  // Track export mutation
  const trackExportMutation = api.resume.trackExport.useMutation();

  const handleAutoSave = useCallback((editorState: string) => {
    setSaveStatus('saving');
    // The LexicalResumeEditor handles the auto-save internally
  }, []);

  const handleTitleSave = () => {
    if (resumeTitle.trim() && resumeTitle !== resume?.title) {
      updateMutation.mutate({
        id: resumeId,
        title: resumeTitle.trim(),
      });
    }
  };

  const handleDelete = () => {
    deleteMutation.mutate({ id: resumeId });
  };

  const handleDuplicate = () => {
    if (resume) {
      duplicateMutation.mutate({
        id: resumeId,
        title: `${resume.title} (Copy)`,
      });
    }
  };

  const handleExport = (format: 'pdf' | 'docx' | 'html' | 'json') => {
    trackExportMutation.mutate({ id: resumeId, format });
    // Here you would implement the actual export functionality
    // For now, just track the export
  };

  const handleShare = () => {
    setShowShareDialog(true);
  };

  const copyShareLink = () => {
    const shareLink = `${window.location.origin}/resumes/${resumeId}/view`;
    navigator.clipboard.writeText(shareLink);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 p-4">
        <div className="max-w-5xl mx-auto space-y-4">
          <div className="h-16 bg-white rounded-lg animate-pulse"></div>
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
              Resume Not Found
            </h3>
            <p className="text-gray-500 mb-4">
              The resume you're looking for doesn't exist or you don't have access to it.
            </p>
            <Button onClick={() => router.push('/resumes')}>
              <ArrowLeft className="w-4 h-4 mr-2" />
              Back to Resumes
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b sticky top-0 z-40">
        <div className="max-w-5xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Button
                variant="ghost"
                size="sm"
                onClick={() => router.push('/resumes')}
              >
                <ArrowLeft className="w-4 h-4 mr-2" />
                Back to Resumes
              </Button>
              
              <Separator orientation="vertical" className="h-6" />
              
              <div className="flex items-center space-x-2">
                {isEditing ? (
                  <Input
                    value={resumeTitle}
                    onChange={(e) => setResumeTitle(e.target.value)}
                    onBlur={handleTitleSave}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        handleTitleSave();
                      }
                    }}
                    className="text-lg font-semibold border-none shadow-none p-0 h-auto"
                    placeholder="Resume title..."
                    autoFocus
                  />
                ) : (
                  <h1 
                    className="text-lg font-semibold cursor-pointer hover:text-blue-600"
                    onClick={() => {
                      setResumeTitle(resume.title);
                      setIsEditing(true);
                    }}
                  >
                    {resume.title}
                  </h1>
                )}
                
                <Badge variant="secondary" className="text-xs">
                  {resume.template.name}
                </Badge>
              </div>
            </div>

            <div className="flex items-center space-x-2">
              {/* Save Status */}
              {saveStatus && (
                <div className="flex items-center space-x-2 text-sm">
                  {saveStatus === 'saving' && (
                    <>
                      <div className="w-2 h-2 bg-yellow-500 rounded-full animate-pulse"></div>
                      <span className="text-yellow-600">Saving...</span>
                    </>
                  )}
                  {saveStatus === 'saved' && (
                    <>
                      <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                      <span className="text-green-600">Saved</span>
                    </>
                  )}
                  {saveStatus === 'error' && (
                    <>
                      <div className="w-2 h-2 bg-red-500 rounded-full"></div>
                      <span className="text-red-600">Error saving</span>
                    </>
                  )}
                </div>
              )}

              {/* Edit Toggle */}
              <Button
                variant={isEditing ? "default" : "outline"}
                size="sm"
                onClick={() => setIsEditing(!isEditing)}
              >
                {isEditing ? (
                  <>
                    <EyeOff className="w-4 h-4 mr-2" />
                    Preview
                  </>
                ) : (
                  <>
                    <Edit3 className="w-4 h-4 mr-2" />
                    Edit
                  </>
                )}
              </Button>

              {/* Actions Dropdown */}
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button variant="outline" size="sm">
                    <MoreVertical className="w-4 h-4" />
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end" className="w-48">
                  <DropdownMenuItem onClick={handleShare}>
                    <Share2 className="w-4 h-4 mr-2" />
                    Share
                  </DropdownMenuItem>
                  <DropdownMenuItem onClick={handleDuplicate}>
                    <Copy className="w-4 h-4 mr-2" />
                    Duplicate
                  </DropdownMenuItem>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem onClick={() => handleExport('pdf')}>
                    <Download className="w-4 h-4 mr-2" />
                    Export as PDF
                  </DropdownMenuItem>
                  <DropdownMenuItem onClick={() => handleExport('docx')}>
                    <Download className="w-4 h-4 mr-2" />
                    Export as Word
                  </DropdownMenuItem>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem>
                    <Sparkles className="w-4 h-4 mr-2" />
                    AI Suggestions
                  </DropdownMenuItem>
                  <DropdownMenuItem>
                    <Settings className="w-4 h-4 mr-2" />
                    Settings
                  </DropdownMenuItem>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem 
                    onClick={() => setShowDeleteDialog(true)}
                    className="text-red-600"
                  >
                    <Trash2 className="w-4 h-4 mr-2" />
                    Delete
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </div>
          </div>

          {/* Resume Meta Info */}
          <div className="flex items-center gap-4 text-sm text-gray-500 mt-2">
            <div className="flex items-center gap-1">
              <Calendar className="w-4 h-4" />
              <span>
                Created {formatDistanceToNow(new Date(resume.createdAt), { addSuffix: true })}
              </span>
            </div>
            {resume.updatedAt !== resume.createdAt && (
              <div className="flex items-center gap-1">
                <Edit3 className="w-4 h-4" />
                <span>
                  Updated {formatDistanceToNow(new Date(resume.updatedAt), { addSuffix: true })}
                </span>
              </div>
            )}
            {resume.exportCount > 0 && (
              <div className="flex items-center gap-1">
                <Download className="w-4 h-4" />
                <span>{resume.exportCount} exports</span>
              </div>
            )}
            {resume.metadata?.aiEnhanced && (
              <Badge variant="outline" className="text-xs">
                <Sparkles className="w-3 h-3 mr-1" />
                AI Enhanced
              </Badge>
            )}
          </div>
        </div>
      </div>

      {/* Editor */}
      <div className="max-w-4xl mx-auto p-6">
        <div className="bg-white rounded-lg shadow-sm overflow-hidden">
          <LexicalResumeEditor
            resumeId={resumeId}
            initialContent={resume.content}
            templateStyles={`
              font-family: ${resume.template.globalStyles?.fontFamily || 'system-ui, -apple-system, sans-serif'};
              ${resume.template.globalStyles?.customCSS || ''}
            `}
            onAutoSave={handleAutoSave}
            readOnly={!isEditing}
          />
        </div>

        {/* Footer Info */}
        {!isEditing && (
          <div className="text-center mt-8 text-sm text-gray-500">
            <p>
              Click <Button variant="link" className="p-0 h-auto text-sm" onClick={() => setIsEditing(true)}>Edit</Button> to make changes, or use the actions menu for more options.
            </p>
          </div>
        )}
      </div>

      {/* Delete Confirmation Dialog */}
      <Dialog open={showDeleteDialog} onOpenChange={setShowDeleteDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Resume</DialogTitle>
            <DialogDescription>
              Are you sure you want to delete "{resume.title}"? This action cannot be undone.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowDeleteDialog(false)}>
              Cancel
            </Button>
            <Button 
              variant="destructive" 
              onClick={handleDelete}
              disabled={deleteMutation.isPending}
            >
              {deleteMutation.isPending ? "Deleting..." : "Delete Resume"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Share Dialog */}
      <Dialog open={showShareDialog} onOpenChange={setShowShareDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Share Resume</DialogTitle>
            <DialogDescription>
              Share a read-only link to your resume with others.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="flex items-center space-x-2">
              <Input
                value={`${window.location.origin}/resumes/${resumeId}/view`}
                readOnly
                className="flex-1"
              />
              <Button onClick={copyShareLink} size="sm">
                <Copy className="w-4 h-4 mr-2" />
                Copy
              </Button>
            </div>
            <Alert>
              <AlertDescription>
                Anyone with this link will be able to view your resume but not edit it.
              </AlertDescription>
            </Alert>
          </div>
          <DialogFooter>
            <Button onClick={() => setShowShareDialog(false)}>Close</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}