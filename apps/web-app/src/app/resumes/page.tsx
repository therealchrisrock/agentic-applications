"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { formatDistanceToNow } from "date-fns";

import {
  Button,
  Card,
  CardContent,
  CardHeader,
  Input,
  Badge,
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@agentic-applications/ui";

// Import fallback components
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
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
  Plus,
  Search,
  Filter,
  FileText,
  Eye,
  Edit,
  Trash2,
  Copy,
  Download,
  MoreVertical,
  Grid3X3,
  List,
  Calendar,
  User,
} from "lucide-react";

import { api } from "~/trpc/react";
import GenerationWizard from "~/components/resume/GenerationWizard";

export default function ResumeLibraryPage() {
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedTemplate, setSelectedTemplate] = useState<string>("");
  const [viewMode, setViewMode] = useState<"grid" | "list">("grid");
  const [showWizard, setShowWizard] = useState(false);
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [resumeToDelete, setResumeToDelete] = useState<string | null>(null);
  
  const router = useRouter();

  // Fetch resumes with search and filters
  const { 
    data: resumesData, 
    isLoading, 
    refetch 
  } = api.resume.list.useQuery({
    search: searchQuery || undefined,
    templateId: selectedTemplate || undefined,
    limit: 20,
  });

  // Fetch templates for filter
  const { data: templatesData } = api.template.getAll.useQuery();

  // Delete mutation
  const deleteMutation = api.resume.delete.useMutation({
    onSuccess: () => {
      refetch();
      setDeleteDialogOpen(false);
      setResumeToDelete(null);
    },
  });

  // Duplicate mutation
  const duplicateMutation = api.resume.duplicate.useMutation({
    onSuccess: () => {
      refetch();
    },
  });

  const handleDelete = (resumeId: string) => {
    setResumeToDelete(resumeId);
    setDeleteDialogOpen(true);
  };

  const confirmDelete = () => {
    if (resumeToDelete) {
      deleteMutation.mutate({ id: resumeToDelete });
    }
  };

  const handleDuplicate = (resumeId: string, originalTitle: string) => {
    const newTitle = `${originalTitle} (Copy)`;
    duplicateMutation.mutate({ id: resumeId, title: newTitle });
  };

  const handleWizardComplete = (resumeId: string) => {
    setShowWizard(false);
    router.push(`/resumes/${resumeId}`);
  };

  const ResumeCard = ({ resume }: { resume: any }) => (
    <Card className="group hover:shadow-md transition-shadow">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div className="flex-1 min-w-0">
            <h3 className="font-medium text-sm truncate">{resume.title}</h3>
            <p className="text-xs text-gray-500 mt-1">
              {resume.template.name} • {resume.template.category}
            </p>
          </div>
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="sm" className="opacity-0 group-hover:opacity-100">
                <MoreVertical className="w-4 h-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem onClick={() => router.push(`/resumes/${resume.id}`)}>
                <Eye className="w-4 h-4 mr-2" />
                View
              </DropdownMenuItem>
              <DropdownMenuItem onClick={() => router.push(`/resumes/${resume.id}/edit`)}>
                <Edit className="w-4 h-4 mr-2" />
                Edit
              </DropdownMenuItem>
              <DropdownMenuItem onClick={() => handleDuplicate(resume.id, resume.title)}>
                <Copy className="w-4 h-4 mr-2" />
                Duplicate
              </DropdownMenuItem>
              <DropdownMenuItem>
                <Download className="w-4 h-4 mr-2" />
                Export
              </DropdownMenuItem>
              <DropdownMenuItem 
                onClick={() => handleDelete(resume.id)}
                className="text-red-600"
              >
                <Trash2 className="w-4 h-4 mr-2" />
                Delete
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </CardHeader>
      <CardContent className="pt-0">
        <div 
          className="aspect-[3/4] bg-gray-100 rounded-lg mb-3 cursor-pointer"
          onClick={() => router.push(`/resumes/${resume.id}`)}
        >
          {resume.template.previewImageUrl && (
            <img 
              src={resume.template.previewImageUrl} 
              alt={resume.title}
              className="w-full h-full object-cover rounded-lg"
            />
          )}
        </div>
        
        <div className="space-y-2">
          <div className="flex items-center justify-between text-xs text-gray-500">
            <span>Modified {formatDistanceToNow(new Date(resume.updatedAt), { addSuffix: true })}</span>
            {resume.exportCount > 0 && (
              <Badge variant="secondary" className="text-xs">
                {resume.exportCount} exports
              </Badge>
            )}
          </div>
          
          <div className="flex gap-1">
            <Button 
              size="sm" 
              variant="outline" 
              className="flex-1 text-xs"
              onClick={() => router.push(`/resumes/${resume.id}`)}
            >
              <Eye className="w-3 h-3 mr-1" />
              View
            </Button>
            <Button 
              size="sm" 
              className="flex-1 text-xs"
              onClick={() => router.push(`/resumes/${resume.id}/edit`)}
            >
              <Edit className="w-3 h-3 mr-1" />
              Edit
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );

  const ResumeListItem = ({ resume }: { resume: any }) => (
    <Card className="p-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <div className="w-12 h-16 bg-gray-100 rounded flex-shrink-0">
            {resume.template.previewImageUrl && (
              <img 
                src={resume.template.previewImageUrl} 
                alt={resume.title}
                className="w-full h-full object-cover rounded"
              />
            )}
          </div>
          <div>
            <h3 className="font-medium">{resume.title}</h3>
            <p className="text-sm text-gray-500">
              {resume.template.name} • Created {formatDistanceToNow(new Date(resume.createdAt), { addSuffix: true })}
            </p>
            <div className="flex items-center gap-2 mt-1">
              <Badge variant="secondary" className="text-xs">
                {resume.template.category}
              </Badge>
              {resume.exportCount > 0 && (
                <Badge variant="outline" className="text-xs">
                  {resume.exportCount} exports
                </Badge>
              )}
            </div>
          </div>
        </div>
        
        <div className="flex items-center space-x-2">
          <Button 
            variant="outline" 
            size="sm"
            onClick={() => router.push(`/resumes/${resume.id}`)}
          >
            <Eye className="w-4 h-4 mr-2" />
            View
          </Button>
          <Button 
            size="sm"
            onClick={() => router.push(`/resumes/${resume.id}/edit`)}
          >
            <Edit className="w-4 h-4 mr-2" />
            Edit
          </Button>
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="sm">
                <MoreVertical className="w-4 h-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem onClick={() => handleDuplicate(resume.id, resume.title)}>
                <Copy className="w-4 h-4 mr-2" />
                Duplicate
              </DropdownMenuItem>
              <DropdownMenuItem>
                <Download className="w-4 h-4 mr-2" />
                Export
              </DropdownMenuItem>
              <DropdownMenuItem 
                onClick={() => handleDelete(resume.id)}
                className="text-red-600"
              >
                <Trash2 className="w-4 h-4 mr-2" />
                Delete
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </div>
    </Card>
  );

  if (showWizard) {
    return (
      <GenerationWizard 
        onComplete={handleWizardComplete}
        onCancel={() => setShowWizard(false)}
      />
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold">My Resumes</h1>
          <p className="text-gray-600">Manage and edit your resume collection</p>
        </div>
        <Button onClick={() => setShowWizard(true)} size="lg">
          <Plus className="w-4 h-4 mr-2" />
          Create Resume
        </Button>
      </div>

      {/* Search and Filters */}
      <div className="flex flex-col sm:flex-row gap-4 mb-6">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
          <Input
            placeholder="Search resumes..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10"
          />
        </div>
        
        <Select value={selectedTemplate} onValueChange={setSelectedTemplate}>
          <SelectTrigger className="w-48">
            <SelectValue placeholder="All templates" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="">All templates</SelectItem>
            {templatesData?.map((template) => (
              <SelectItem key={template.id} value={template.id}>
                {template.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <div className="flex rounded-md border border-input">
          <Button
            variant={viewMode === "grid" ? "default" : "ghost"}
            size="sm"
            onClick={() => setViewMode("grid")}
            className="rounded-r-none"
          >
            <Grid3X3 className="w-4 h-4" />
          </Button>
          <Button
            variant={viewMode === "list" ? "default" : "ghost"}
            size="sm"
            onClick={() => setViewMode("list")}
            className="rounded-l-none"
          >
            <List className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {/* Resumes Grid/List */}
      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {[1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
            <Card key={i} className="animate-pulse">
              <CardHeader>
                <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                <div className="h-3 bg-gray-200 rounded w-1/2"></div>
              </CardHeader>
              <CardContent>
                <div className="aspect-[3/4] bg-gray-200 rounded mb-3"></div>
                <div className="space-y-2">
                  <div className="h-3 bg-gray-200 rounded"></div>
                  <div className="h-8 bg-gray-200 rounded"></div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : !resumesData?.resumes.length ? (
        <div className="text-center py-16">
          <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <h3 className="text-xl font-medium text-gray-600 mb-2">No resumes found</h3>
          <p className="text-gray-500 mb-6">
            {searchQuery || selectedTemplate 
              ? "Try adjusting your search or filters"
              : "Get started by creating your first resume"
            }
          </p>
          {!searchQuery && !selectedTemplate && (
            <Button onClick={() => setShowWizard(true)} size="lg">
              <Plus className="w-4 h-4 mr-2" />
              Create Your First Resume
            </Button>
          )}
        </div>
      ) : (
        <>
          <div className={viewMode === "grid" 
            ? "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6" 
            : "space-y-4"
          }>
            {resumesData.resumes.map((resume) => 
              viewMode === "grid" ? (
                <ResumeCard key={resume.id} resume={resume} />
              ) : (
                <ResumeListItem key={resume.id} resume={resume} />
              )
            )}
          </div>

          {resumesData.hasMore && (
            <div className="text-center mt-8">
              <Button variant="outline">Load More</Button>
            </div>
          )}
        </>
      )}

      {/* Delete Confirmation Dialog */}
      <Dialog open={deleteDialogOpen} onOpenChange={setDeleteDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Resume</DialogTitle>
            <DialogDescription>
              Are you sure you want to delete this resume? This action cannot be undone.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="outline" onClick={() => setDeleteDialogOpen(false)}>
              Cancel
            </Button>
            <Button 
              variant="destructive" 
              onClick={confirmDelete}
              disabled={deleteMutation.isPending}
            >
              {deleteMutation.isPending ? "Deleting..." : "Delete"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}