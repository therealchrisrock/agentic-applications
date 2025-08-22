import { 
  Card, 
  CardContent, 
  CardDescription, 
  CardHeader, 
  CardTitle,
  Button,
  Badge,
  Progress,
  Avatar,
  AvatarFallback,
  AvatarImage 
} from "@agentic-applications/ui";
import Link from "next/link";

export default function DashboardPage() {
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
              <span className="text-primary-foreground font-bold text-sm">AI</span>
            </div>
            <span className="text-xl font-bold text-foreground">ResumeGen</span>
          </div>
          <div className="flex items-center space-x-4">
            <Link href="/templates">
              <Button variant="ghost" size="sm" className="text-foreground">
                Templates
              </Button>
            </Link>
            <Button variant="ghost" size="sm" className="text-foreground">
              Job Tracker
            </Button>
            <Avatar className="w-8 h-8">
              <AvatarImage src="/professional-headshot.png" />
              <AvatarFallback className="bg-primary text-primary-foreground">JD</AvatarFallback>
            </Avatar>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-foreground mb-2">Welcome back, John!</h1>
          <p className="text-muted-foreground">Here&apos;s your resume building progress and job search insights.</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <Card className="bg-card border-border">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Total Resumes</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">3</div>
              <p className="text-xs text-accent">+1 this week</p>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Applications Sent</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">12</div>
              <p className="text-xs text-accent">+3 this week</p>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Interview Requests</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">4</div>
              <p className="text-xs text-accent">+2 this week</p>
            </CardContent>
          </Card>
          <Card className="bg-card border-border">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">Profile Strength</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">85%</div>
              <Progress value={85} className="mt-2" />
            </CardContent>
          </Card>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* AI Suggestions */}
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle className="text-foreground flex items-center gap-2">
                  <span className="text-primary">🤖</span>
                  AI Resume Suggestions
                </CardTitle>
                <CardDescription className="text-muted-foreground">
                  Personalized recommendations to improve your resume
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="p-4 bg-accent/5 border border-accent/20 rounded-lg">
                  <div className="flex items-start justify-between">
                    <div>
                      <h4 className="font-medium text-foreground">Add Technical Skills Section</h4>
                      <p className="text-sm text-muted-foreground mt-1">
                        Based on your Software Engineer applications, consider highlighting React, TypeScript, and
                        Node.js
                      </p>
                    </div>
                    <Button size="sm" className="bg-primary hover:bg-primary/90 text-primary-foreground">
                      Apply
                    </Button>
                  </div>
                </div>
                <div className="p-4 bg-accent/5 border border-accent/20 rounded-lg">
                  <div className="flex items-start justify-between">
                    <div>
                      <h4 className="font-medium text-foreground">Optimize for ATS</h4>
                      <p className="text-sm text-muted-foreground mt-1">
                        Your resume could benefit from more industry keywords for better ATS compatibility
                      </p>
                    </div>
                    <Button size="sm" variant="outline" className="border-border text-foreground bg-transparent">
                      Review
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Recent Activity */}
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle className="text-foreground">Recent Activity</CardTitle>
                <CardDescription className="text-muted-foreground">
                  Your latest resume and application updates
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center gap-4">
                    <div className="w-2 h-2 bg-primary rounded-full"></div>
                    <div className="flex-1">
                      <p className="text-sm text-foreground">Updated "Software Engineer Resume" template</p>
                      <p className="text-xs text-muted-foreground">2 hours ago</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="w-2 h-2 bg-accent rounded-full"></div>
                    <div className="flex-1">
                      <p className="text-sm text-foreground">Applied to Frontend Developer at TechCorp</p>
                      <p className="text-xs text-muted-foreground">1 day ago</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="w-2 h-2 bg-muted-foreground rounded-full"></div>
                    <div className="flex-1">
                      <p className="text-sm text-foreground">Created new resume from Modern template</p>
                      <p className="text-xs text-muted-foreground">3 days ago</p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Quick Actions */}
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle className="text-foreground">Quick Actions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <Link href="/builder">
                  <Button className="w-full bg-primary hover:bg-primary/90 text-primary-foreground">
                    Create New Resume
                  </Button>
                </Link>
                <Link href="/templates">
                  <Button variant="outline" className="w-full border-border text-foreground bg-transparent">
                    Browse Templates
                  </Button>
                </Link>
                <Button variant="outline" className="w-full border-border text-foreground bg-transparent">
                  Track Applications
                </Button>
              </CardContent>
            </Card>

            {/* Profile Completion */}
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle className="text-foreground">Profile Completion</CardTitle>
                <CardDescription className="text-muted-foreground">
                  Complete your profile for better AI suggestions
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-foreground">Profile Strength</span>
                    <span className="text-muted-foreground">85%</span>
                  </div>
                  <Progress value={85} />
                </div>
                <div className="space-y-2">
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 bg-primary rounded-full"></div>
                    <span className="text-sm text-foreground">Basic Info</span>
                    <Badge variant="secondary" className="ml-auto bg-accent/10 text-accent-foreground">
                      Complete
                    </Badge>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 bg-primary rounded-full"></div>
                    <span className="text-sm text-foreground">Work Experience</span>
                    <Badge variant="secondary" className="ml-auto bg-accent/10 text-accent-foreground">
                      Complete
                    </Badge>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 bg-muted-foreground rounded-full"></div>
                    <span className="text-sm text-foreground">Skills & Certifications</span>
                    <Badge variant="outline" className="ml-auto border-border text-muted-foreground">
                      Pending
                    </Badge>
                  </div>
                </div>
                <Link href="/profile">
                  <Button variant="outline" size="sm" className="w-full border-border text-foreground bg-transparent">
                    Complete Profile
                  </Button>
                </Link>
              </CardContent>
            </Card>

            {/* Recent Applications */}
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle className="text-foreground">Recent Applications</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="space-y-2">
                  <div className="flex justify-between items-start">
                    <div>
                      <p className="text-sm font-medium text-foreground">Frontend Developer</p>
                      <p className="text-xs text-muted-foreground">TechCorp</p>
                    </div>
                    <Badge className="bg-accent/10 text-accent-foreground border-accent/20">Applied</Badge>
                  </div>
                  <div className="flex justify-between items-start">
                    <div>
                      <p className="text-sm font-medium text-foreground">React Developer</p>
                      <p className="text-xs text-muted-foreground">StartupXYZ</p>
                    </div>
                    <Badge className="bg-primary/10 text-primary border-primary/20">Interview</Badge>
                  </div>
                  <div className="flex justify-between items-start">
                    <div>
                      <p className="text-sm font-medium text-foreground">Full Stack Engineer</p>
                      <p className="text-xs text-muted-foreground">BigTech Inc</p>
                    </div>
                    <Badge variant="outline" className="border-border text-muted-foreground">
                      Pending
                    </Badge>
                  </div>
                </div>
                <Button variant="outline" size="sm" className="w-full border-border text-foreground bg-transparent">
                  View All Applications
                </Button>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}