import { Button, Card, CardContent, CardDescription, CardHeader, CardTitle, Badge, Input, Label, Textarea } from "@agentic-applications/ui";
import { ArrowLeft, FileText, Send, Sparkles } from "lucide-react";

interface QuickApplyProps {
  onNavigate: (view: string) => void;
}

export function QuickApply({ onNavigate }: QuickApplyProps) {
  return (
    <div className="w-80 h-screen bg-background border-l border-border flex flex-col">
      {/* Extension Header */}
      <div className="p-4 border-b border-border bg-card">
        <div className="flex items-center space-x-3">
          <Button 
            size="sm" 
            variant="ghost" 
            className="p-1 h-6 w-6"
            onClick={() => onNavigate('resume-match')}
          >
            <ArrowLeft className="h-3 w-3" />
          </Button>
          <div className="flex items-center space-x-2">
            <Send className="h-4 w-4 text-primary" />
            <span className="text-sm font-semibold text-foreground">Quick Apply</span>
          </div>
        </div>
      </div>

      {/* Apply Content */}
      <div className="flex-1 p-4 space-y-4 overflow-y-auto">
        {/* Job Summary */}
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

        {/* Resume Selection */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground flex items-center space-x-2">
              <FileText className="h-3 w-3" />
              <span>Resume</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between p-2 bg-primary/5 border border-primary/20 rounded">
              <div>
                <span className="text-xs font-medium text-foreground">Software Engineer Resume</span>
                <p className="text-xs text-muted-foreground">Optimized for this job</p>
              </div>
              <Badge>Selected</Badge>
            </div>
            <Button size="sm" variant="outline" className="w-full">
              Choose Different Resume
            </Button>
          </CardContent>
        </Card>

        {/* Cover Letter */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground flex items-center space-x-2">
              <Sparkles className="h-3 w-3 text-accent" />
              <span>AI Cover Letter</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Textarea
              placeholder="AI-generated cover letter will appear here..."
              className="resize-none h-20"
              defaultValue="Dear Hiring Manager,

I am excited to apply for the Senior Software Engineer position at Google. With 5+ years of experience in React, TypeScript, and cloud technologies, I am confident in my ability to contribute to your team's success..."
            />
            <div className="flex space-x-2">
              <Button size="sm" variant="outline" className="flex-1">
                <Sparkles className="h-3 w-3 mr-1" />
                Regenerate
              </Button>
              <Button size="sm" variant="outline" className="flex-1">
                Edit
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Additional Info */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm text-foreground">Additional Information</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="space-y-2">
              <Label htmlFor="phone" className="text-xs text-foreground">
                Phone Number
              </Label>
              <Input
                id="phone"
                placeholder="(555) 123-4567"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="linkedin" className="text-xs text-foreground">
                LinkedIn Profile
              </Label>
              <Input
                id="linkedin"
                placeholder="linkedin.com/in/yourprofile"
              />
            </div>
          </CardContent>
        </Card>

        {/* Application Actions */}
        <div className="space-y-2">
          <Button size="sm" className="w-full">
            <Send className="h-3 w-3 mr-1" />
            Submit Application
          </Button>
          <Button variant="outline" size="sm" className="w-full">
            Save as Draft
          </Button>
        </div>
      </div>
    </div>
  );
}