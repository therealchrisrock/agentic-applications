import { Button, Card, CardContent, CardDescription, CardHeader, CardTitle, Badge, Progress } from "@agentic-applications/ui";
import { ArrowLeft, TrendingUp, AlertCircle, CheckCircle } from "lucide-react";

interface JobAnalysisProps {
  onNavigate: (view: string) => void;
}

export function JobAnalysis({ onNavigate }: JobAnalysisProps) {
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
            <span className="text-sm font-semibold text-foreground">Job Analysis</span>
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
              <Badge>89%</Badge>
            </div>
          </CardContent>
        </Card>

        {/* Match Analysis */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground flex items-center space-x-2">
              <TrendingUp className="h-3 w-3 text-accent" />
              <span>Resume Match</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="space-y-2">
              <div className="flex justify-between text-xs">
                <span className="text-muted-foreground">Skills Match</span>
                <span className="text-foreground">92%</span>
              </div>
              <Progress value={92} className="h-1" />
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-xs">
                <span className="text-muted-foreground">Experience Match</span>
                <span className="text-foreground">85%</span>
              </div>
              <Progress value={85} className="h-1" />
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-xs">
                <span className="text-muted-foreground">Keywords Match</span>
                <span className="text-foreground">91%</span>
              </div>
              <Progress value={91} className="h-1" />
            </div>
          </CardContent>
        </Card>

        {/* Key Insights */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground">Key Insights</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="flex items-start space-x-2">
              <CheckCircle className="h-3 w-3 text-accent mt-0.5 flex-shrink-0" />
              <span className="text-xs text-foreground">Strong match for React & TypeScript skills</span>
            </div>
            <div className="flex items-start space-x-2">
              <CheckCircle className="h-3 w-3 text-accent mt-0.5 flex-shrink-0" />
              <span className="text-xs text-foreground">Experience level aligns well</span>
            </div>
            <div className="flex items-start space-x-2">
              <AlertCircle className="h-3 w-3 text-destructive mt-0.5 flex-shrink-0" />
              <span className="text-xs text-foreground">Missing: Kubernetes, Docker experience</span>
            </div>
          </CardContent>
        </Card>

        {/* Missing Keywords */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground">Suggested Keywords</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-1">
              <Badge variant="outline">
                Kubernetes
              </Badge>
              <Badge variant="outline">
                Docker
              </Badge>
              <Badge variant="outline">
                Microservices
              </Badge>
              <Badge variant="outline">
                AWS
              </Badge>
            </div>
          </CardContent>
        </Card>

        {/* Actions */}
        <div className="space-y-2">
          <Button 
            size="sm"
            className="w-full"
            onClick={() => onNavigate('resume-match')}
          >
            Optimize Resume
          </Button>
          <Button 
            variant="outline" 
            size="sm"
            className="w-full"
            onClick={() => onNavigate('quick-apply')}
          >
            Quick Apply
          </Button>
        </div>
      </div>
    </div>
  );
}