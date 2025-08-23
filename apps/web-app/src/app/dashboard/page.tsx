"use client";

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
import { api } from "~/trpc/react";
import { Sparkles, TrendingUp, Clock, CheckCircle, AlertCircle, User } from "lucide-react";

// Loading skeleton components
function StatsCardSkeleton() {
  return (
    <Card>
      <CardHeader className="pb-2">
        <div className="h-4 bg-muted rounded animate-pulse w-20"></div>
      </CardHeader>
      <CardContent>
        <div className="h-8 bg-muted rounded animate-pulse w-12 mb-2"></div>
        <div className="h-3 bg-muted rounded animate-pulse w-16"></div>
      </CardContent>
    </Card>
  );
}

function ActivityItemSkeleton() {
  return (
    <div className="flex items-center gap-4">
      <div className="w-2 h-2 bg-muted rounded-full animate-pulse"></div>
      <div className="flex-1">
        <div className="h-4 bg-muted rounded animate-pulse w-48 mb-1"></div>
        <div className="h-3 bg-muted rounded animate-pulse w-20"></div>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { data: analytics, isLoading, error } = api.dashboard.getAnalytics.useQuery();

  if (error) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <Card className="max-w-md">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-destructive">
              <AlertCircle className="h-5 w-5" />
              Error Loading Dashboard
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-muted-foreground mb-4">
              We couldn't load your dashboard data. Please try refreshing the page.
            </p>
            <Button onClick={() => window.location.reload()}>
              Refresh Page
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  const userName = analytics?.profile?.fullName ?? "there";
  const profileStrength = analytics?.stats?.profileStrength ?? 0;
  const totalResumes = analytics?.stats?.totalResumes ?? 0;
  const resumesThisWeek = analytics?.stats?.resumesThisWeek ?? 0;
  const totalApplications = analytics?.stats?.totalApplications ?? 0;
  const applicationsThisWeek = analytics?.stats?.applicationsThisWeek ?? 0;
  const interviewRequests = analytics?.stats?.interviewRequests ?? 0;
  const interviewsThisWeek = analytics?.stats?.interviewsThisWeek ?? 0;

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
              <span className="text-primary-foreground font-bold text-sm">AI</span>
            </div>
            <span className="text-xl font-bold text-foreground">Agent CV</span>
          </div>
          <div className="flex items-center space-x-4">
            <Link href="/templates">
              <Button variant="ghost" size="sm">
                Templates
              </Button>
            </Link>
            <Link href="/jobs">
              <Button variant="ghost" size="sm">
                Jobs
              </Button>
            </Link>
            <Avatar className="w-8 h-8">
              <AvatarImage src="/professional-headshot.png" />
              <AvatarFallback className="bg-primary text-primary-foreground">
                {userName === "there" ? <User className="h-4 w-4" /> : userName.charAt(0).toUpperCase()}
              </AvatarFallback>
            </Avatar>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-foreground mb-2">
            Welcome back{userName !== "there" ? `, ${userName}!` : "!"}
          </h1>
          <p className="text-muted-foreground">Here&apos;s your CV building progress and job search insights.</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          {isLoading ? (
            <>
              <StatsCardSkeleton />
              <StatsCardSkeleton />
              <StatsCardSkeleton />
              <StatsCardSkeleton />
            </>
          ) : (
            <>
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-muted-foreground">Total CVs</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-foreground">{totalResumes}</div>
                  <p className="text-xs text-accent">
                    {resumesThisWeek > 0 ? `+${resumesThisWeek} this week` : "No new CVs this week"}
                  </p>
                </CardContent>
              </Card>
              
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-muted-foreground">Applications Sent</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-foreground">{totalApplications}</div>
                  <p className="text-xs text-accent">
                    {applicationsThisWeek > 0 ? `+${applicationsThisWeek} this week` : "No applications this week"}
                  </p>
                </CardContent>
              </Card>
              
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-muted-foreground">Interview Requests</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-foreground">{interviewRequests}</div>
                  <p className="text-xs text-accent">
                    {interviewsThisWeek > 0 ? `+${interviewsThisWeek} this week` : "No interviews this week"}
                  </p>
                </CardContent>
              </Card>
              
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-muted-foreground">Profile Strength</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-foreground">{profileStrength}%</div>
                  <Progress value={profileStrength} className="mt-2" />
                </CardContent>
              </Card>
            </>
          )}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* AI Suggestions */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Sparkles className="h-5 w-5 text-primary" />
                  AI CV Suggestions
                </CardTitle>
                <CardDescription>
                  Personalized recommendations to improve your CV
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {isLoading ? (
                  <div className="space-y-4">
                    <div className="p-4 bg-accent/5 border border-accent/20 rounded-lg animate-pulse">
                      <div className="h-5 bg-muted rounded w-48 mb-2"></div>
                      <div className="h-4 bg-muted rounded w-full"></div>
                    </div>
                    <div className="p-4 bg-accent/5 border border-accent/20 rounded-lg animate-pulse">
                      <div className="h-5 bg-muted rounded w-40 mb-2"></div>
                      <div className="h-4 bg-muted rounded w-full"></div>
                    </div>
                  </div>
                ) : analytics?.aiSuggestions && analytics.aiSuggestions.length > 0 ? (
                  analytics.aiSuggestions.map((suggestion) => (
                    <div key={suggestion.id} className="p-4 bg-accent/5 border border-accent/20 rounded-lg">
                      <div className="flex items-start justify-between">
                        <div>
                          <h4 className="font-medium text-foreground">{suggestion.title}</h4>
                          <p className="text-sm text-muted-foreground mt-1">
                            {suggestion.description}
                          </p>
                        </div>
                        <Button size="sm">
                          {suggestion.action}
                        </Button>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="p-4 bg-accent/5 border border-accent/20 rounded-lg">
                    <div className="flex items-center gap-2">
                      <CheckCircle className="h-5 w-5 text-accent" />
                      <div>
                        <h4 className="font-medium text-foreground">Great job!</h4>
                        <p className="text-sm text-muted-foreground mt-1">
                          Your profile looks good. Create your first CV to get personalized suggestions.
                        </p>
                      </div>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Recent Activity */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Clock className="h-5 w-5" />
                  Recent Activity
                </CardTitle>
                <CardDescription>
                  Your latest CV and application updates
                </CardDescription>
              </CardHeader>
              <CardContent>
                {isLoading ? (
                  <div className="space-y-4">
                    <ActivityItemSkeleton />
                    <ActivityItemSkeleton />
                    <ActivityItemSkeleton />
                  </div>
                ) : analytics?.recentActivity && analytics.recentActivity.length > 0 ? (
                  <div className="space-y-4">
                    {analytics.recentActivity.map((activity) => (
                      <div key={activity.id} className="flex items-center gap-4">
                        <div className="w-2 h-2 bg-primary rounded-full"></div>
                        <div className="flex-1">
                          <p className="text-sm text-foreground">{activity.title}</p>
                          <p className="text-xs text-muted-foreground">
                            {activity.description} • {activity.timestamp.toLocaleDateString()}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-8">
                    <Clock className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                    <p className="text-muted-foreground">No recent activity</p>
                    <p className="text-sm text-muted-foreground">
                      Start building your CV to see activity here
                    </p>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Quick Actions */}
            <Card>
              <CardHeader>
                <CardTitle>Quick Actions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <Link href="/builder">
                  <Button className="w-full">
                    Create New CV
                  </Button>
                </Link>
                <Link href="/templates">
                  <Button variant="outline" className="w-full">
                    Browse Templates
                  </Button>
                </Link>
                <Button variant="outline" className="w-full" disabled>
                  Track Applications <Badge variant="secondary" className="ml-2">Soon</Badge>
                </Button>
              </CardContent>
            </Card>

            {/* Profile Completion */}
            <Card>
              <CardHeader>
                <CardTitle>Profile Completion</CardTitle>
                <CardDescription>
                  Complete your profile for better AI suggestions
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {isLoading ? (
                  <div className="space-y-2">
                    <div className="h-4 bg-muted rounded animate-pulse w-24"></div>
                    <div className="h-2 bg-muted rounded animate-pulse w-full"></div>
                  </div>
                ) : (
                  <>
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-foreground">Profile Strength</span>
                        <span className="text-muted-foreground">{profileStrength}%</span>
                      </div>
                      <Progress value={profileStrength} />
                    </div>
                    <div className="space-y-2">
                      <div className="flex items-center gap-2">
                        <div className={`w-2 h-2 rounded-full ${analytics?.profile?.fullName ? 'bg-primary' : 'bg-muted-foreground'}`}></div>
                        <span className="text-sm text-foreground">Basic Info</span>
                        <Badge variant={analytics?.profile?.fullName ? "default" : "outline"} className="ml-auto">
                          {analytics?.profile?.fullName ? "Complete" : "Pending"}
                        </Badge>
                      </div>
                      <div className="flex items-center gap-2">
                        <div className={`w-2 h-2 rounded-full ${analytics?.profile?.hasWorkExperience ? 'bg-primary' : 'bg-muted-foreground'}`}></div>
                        <span className="text-sm text-foreground">Work Experience</span>
                        <Badge variant={analytics?.profile?.hasWorkExperience ? "default" : "outline"} className="ml-auto">
                          {analytics?.profile?.hasWorkExperience ? "Complete" : "Pending"}
                        </Badge>
                      </div>
                      <div className="flex items-center gap-2">
                        <div className={`w-2 h-2 rounded-full ${analytics?.profile?.hasSkills ? 'bg-primary' : 'bg-muted-foreground'}`}></div>
                        <span className="text-sm text-foreground">Skills & Certifications</span>
                        <Badge variant={analytics?.profile?.hasSkills ? "default" : "outline"} className="ml-auto">
                          {analytics?.profile?.hasSkills ? "Complete" : "Pending"}
                        </Badge>
                      </div>
                    </div>
                    <Link href="/profile">
                      <Button variant="outline" size="sm" className="w-full">
                        Complete Profile
                      </Button>
                    </Link>
                  </>
                )}
              </CardContent>
            </Card>

            {/* Recent Applications */}
            <Card>
              <CardHeader>
                <CardTitle>Recent Applications</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {totalApplications === 0 ? (
                  <div className="text-center py-4">
                    <TrendingUp className="h-8 w-8 text-muted-foreground mx-auto mb-2" />
                    <p className="text-sm text-muted-foreground">No applications yet</p>
                    <p className="text-xs text-muted-foreground">
                      Start applying to jobs to track your progress
                    </p>
                  </div>
                ) : (
                  <>
                    {/* This would be populated with real application data */}
                    <div className="text-center py-4">
                      <p className="text-sm text-muted-foreground">Job application tracking</p>
                      <Badge variant="secondary" className="mt-2">Coming Soon</Badge>
                    </div>
                  </>
                )}
                <Button variant="outline" size="sm" className="w-full" disabled>
                  View All Applications <Badge variant="secondary" className="ml-2">Soon</Badge>
                </Button>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}