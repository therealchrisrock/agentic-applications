import { Button, Card, CardContent, CardDescription, CardHeader, CardTitle, Badge, Progress } from "@agentic-applications/ui";
import { ArrowLeft, CheckCircle } from "lucide-react";

interface ResumeMatchProps {
  onNavigate: (view: string) => void;
}

export function ResumeMatch({ onNavigate }: ResumeMatchProps) {
  return (
    <div className="w-80 h-screen bg-background border-l border-border flex flex-col">
      {/* Extension Header */}
      <div className="p-4 border-b border-border bg-card">
        <div className="flex items-center space-x-3">
          <Button 
            size="sm" 
            variant="ghost" 
            className="p-1 h-6 w-6"
            onClick={() => onNavigate('dashboard')}
          >
            <ArrowLeft className="h-3 w-3" />
          </Button>
          <div className="flex items-center space-x-2">
            <div className="w-6 h-6 bg-primary rounded-md flex items-center justify-center">
              <span className="text-primary-foreground font-bold text-xs">AI</span>
            </div>
            <span className="text-sm font-semibold text-foreground">Resume Match</span>
          </div>
        </div>
      </div>

      {/* Analysis Content */}
      <div className="flex-1 p-4 space-y-4 overflow-y-auto">
        {/* Job Info */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground">Senior Software Engineer</CardTitle>
            <CardDescription className="text-xs text-muted-foreground">Google • Mountain View, CA</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <span className="text-xs text-muted-foreground">Match Score</span>
              <Badge>96%</Badge>
            </div>
          </CardContent>
        </Card>

        {/* Optimized Resume */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground">Optimized Resume</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs text-foreground font-medium">Software Engineer Resume</span>
              <Badge>Optimized</Badge>
            </div>
            <div className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="text-muted-foreground">ATS Score</span>
                <span className="text-foreground">96%</span>
              </div>
              <Progress value={96} className="h-1" />
            </div>
            <div className="text-xs text-muted-foreground">
              Added: Kubernetes, Docker, AWS • Improved keyword density
            </div>
          </CardContent>
        </Card>

        {/* Changes Made */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground">Changes Made</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="flex items-start space-x-2">
              <CheckCircle className="h-3 w-3 text-accent mt-0.5 flex-shrink-0" />
              <span className="text-xs text-foreground">Added "Kubernetes orchestration" to experience</span>
            </div>
            <div className="flex items-start space-x-2">
              <CheckCircle className="h-3 w-3 text-accent mt-0.5 flex-shrink-0" />
              <span className="text-xs text-foreground">Enhanced Docker containerization skills</span>
            </div>
            <div className="flex items-start space-x-2">
              <CheckCircle className="h-3 w-3 text-accent mt-0.5 flex-shrink-0" />
              <span className="text-xs text-foreground">Updated skills section with AWS services</span>
            </div>
          </CardContent>
        </Card>

        {/* Actions */}
        <div className="space-y-2">
          <Button 
            size="sm"
            className="w-full"
            onClick={() => onNavigate('quick-apply')}
          >
            Continue to Apply
          </Button>
          <Button 
            variant="outline" 
            size="sm"
            className="w-full"
          >
            Download Resume
          </Button>
        </div>
      </div>
    </div>
  );
}