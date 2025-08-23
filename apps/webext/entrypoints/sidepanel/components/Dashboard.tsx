import { Button, Card, CardContent, CardHeader, CardTitle, Badge, Progress } from "@agentic-applications/ui";

interface DashboardProps {
  onNavigate: (view: string) => void;
}

export function Dashboard({ onNavigate }: DashboardProps) {
  return (
    <div className="w-80 h-screen bg-background border-l border-border flex flex-col">
      {/* Extension Header */}
      <div className="p-4 border-b border-border bg-card">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-6 h-6 bg-primary rounded-md flex items-center justify-center">
              <span className="text-primary-foreground font-bold text-xs">AI</span>
            </div>
            <span className="text-sm font-semibold text-foreground">ResumeGen</span>
          </div>
          <div className="w-6 h-6 bg-accent/10 rounded-full flex items-center justify-center">
            <span className="text-accent text-xs">JD</span>
          </div>
        </div>
      </div>

      {/* Dashboard Content */}
      <div className="flex-1 p-4 space-y-4 overflow-y-auto">
        {/* Quick Stats */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground">This Week</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-xs text-muted-foreground">Jobs Analyzed</span>
              <Badge variant="secondary">
                12
              </Badge>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-xs text-muted-foreground">Applications</span>
              <Badge variant="secondary">
                5
              </Badge>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-xs text-muted-foreground">Match Score Avg</span>
              <Badge variant="secondary">
                87%
              </Badge>
            </div>
          </CardContent>
        </Card>

        {/* Current Resume */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground">Active Resume</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs text-foreground font-medium">Software Engineer Resume</span>
              <Badge>Updated</Badge>
            </div>
            <div className="space-y-1">
              <div className="flex justify-between text-xs">
                <span className="text-muted-foreground">ATS Score</span>
                <span className="text-foreground">92%</span>
              </div>
              <Progress value={92} className="h-1" />
            </div>
            <Button 
              size="sm" 
              variant="outline" 
              className="w-full"
              onClick={() => onNavigate('resume-match')}
            >
              Optimize for Job
            </Button>
          </CardContent>
        </Card>

        {/* Recent Activity */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground">Recent Activity</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-accent rounded-full"></div>
              <span className="text-xs text-foreground">Analyzed Google SWE role</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-primary rounded-full"></div>
              <span className="text-xs text-foreground">Applied to Meta position</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-muted-foreground rounded-full"></div>
              <span className="text-xs text-muted-foreground">Updated resume keywords</span>
            </div>
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <div className="space-y-2">
          <Button 
            size="sm"
            className="w-full"
            onClick={() => onNavigate('job-analysis')}
          >
            Analyze Current Job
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