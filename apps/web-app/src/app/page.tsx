import Link from "next/link";
import { type Metadata } from "next";
import { 
  Button, 
  Card, 
  CardContent, 
  CardDescription, 
  CardHeader, 
  CardTitle,
  Badge,
  Avatar,
  AvatarFallback,
  AvatarImage
} from "@agentic-applications/ui";
import { Sparkles, TrendingUp, Zap, Target, BarChart3, User, Globe, Chrome } from "lucide-react";

import { auth } from "~/server/auth";
import { api, HydrateClient } from "~/trpc/server";

export const metadata: Metadata = {
  title: "Agent CV - AI-Powered Resume Builder | Land Your Dream Job 10x Faster",
  description: "Complete AI career acceleration platform with intelligent browser extension. Auto-analyze jobs, generate tailored CVs, create professional microsites. Transform your job search on Indeed, LinkedIn & beyond.",
  openGraph: {
    title: "Agent CV - AI-Powered Resume Builder | Land Your Dream Job 10x Faster",
    description: "Complete AI career acceleration platform with intelligent browser extension. Auto-analyze jobs, generate tailored CVs, create professional microsites. Transform your job search on Indeed, LinkedIn & beyond.",
    url: "https://agentcv.com",
  },
  twitter: {
    title: "Agent CV - AI-Powered Resume Builder | Land Your Dream Job 10x Faster",
    description: "Complete AI career acceleration platform with intelligent browser extension. Auto-analyze jobs, generate tailored CVs, create professional microsites.",
  },
};

export default async function Home() {
  const session = await auth();

  if (session?.user) {
    void api.profile.get.prefetch();
  }

  return (
    <HydrateClient>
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
              {/* Navigation for both logged in and logged out users */}
              <Link href="/templates">
                <Button variant="ghost" size="sm">
                  Templates
                </Button>
              </Link>
              <Link href="/pricing">
                <Button variant="ghost" size="sm">
                  Pricing
                </Button>
              </Link>
              {session?.user ? (
                <>
                  <Link href="/dashboard">
                    <Button variant="ghost" size="sm">
                      Dashboard
                    </Button>
                  </Link>
                  <Link href="/jobs">
                    <Button variant="ghost" size="sm">
                      Jobs
                    </Button>
                  </Link>
                  <Link href="/resumes">
                    <Button variant="ghost" size="sm">
                      Resumes
                    </Button>
                  </Link>
                  <Avatar className="w-8 h-8">
                    <AvatarImage src={session.user.image ?? "/professional-headshot.png"} />
                    <AvatarFallback className="bg-primary text-primary-foreground">
                      {session.user.name ? session.user.name.charAt(0).toUpperCase() : <User className="h-4 w-4" />}
                    </AvatarFallback>
                  </Avatar>
                </>
              ) : (
                <>
                  <Link href="/auth/signin">
                    <Button variant="ghost">
                      Sign In
                    </Button>
                  </Link>
                  <Link href="/auth/signup">
                    <Button>Get Started</Button>
                  </Link>
                </>
              )}
            </div>
          </div>
        </header>

        {/* Hero Section */}
        <section className="container mx-auto px-4 py-16 text-center">
          <Badge className="mb-4">
            <Sparkles className="w-3 h-3 mr-1" />
            AI Career Acceleration Platform
          </Badge>
          <h1 className="text-4xl md:text-6xl font-bold text-foreground mb-6">
            Land Your Dream Job <span className="text-primary">10x Faster</span>
          </h1>
          <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto">
            The complete AI-powered job search platform with intelligent browser extension. Analyze jobs as you browse, auto-fill applications with optimized CVs, create your professional microsite, and accelerate your career with real-time intelligence.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            {session?.user ? (
              <>
                <Link href="/dashboard">
                  <Button size="lg">
                    Go to Dashboard
                  </Button>
                </Link>
                <Link href="/templates">
                  <Button size="lg" variant="outline">
                    Browse Templates
                  </Button>
                </Link>
              </>
            ) : (
              <>
                <Link href="/auth/signup">
                  <Button size="lg">
                    Accelerate Your Career
                  </Button>
                </Link>
                <Link href="/templates">
                  <Button size="lg" variant="outline">
                    View Templates
                  </Button>
                </Link>
              </>
            )}
          </div>
        </section>

        {/* Features Section */}
        <section className="container mx-auto px-4 py-16">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-foreground mb-4">Why Choose Agent CV?</h2>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              From intelligent browser extension that works on job boards like Indeed and LinkedIn, to automated CV optimization and personalized microsites, Agent CV transforms every step of your job search with seamless automation.
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            <Card>
              <CardHeader>
                <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center mb-4">
                  <Chrome className="w-6 h-6 text-primary" />
                </div>
                <CardTitle>Intelligent Browser Extension</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription>
                  Works seamlessly on Indeed, LinkedIn, and job boards. Auto-analyzes postings, generates tailored CVs, and fills applications with optimized data instantly.
                </CardDescription>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <div className="w-12 h-12 bg-accent/10 rounded-lg flex items-center justify-center mb-4">
                  <Zap className="w-6 h-6 text-accent" />
                </div>
                <CardTitle>Instant CV Optimization</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription>
                  AI automatically tailors your CV for each job application, optimizing keywords, skills, and content to maximize your ATS score and interview chances.
                </CardDescription>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center mb-4">
                  <BarChart3 className="w-6 h-6 text-primary" />
                </div>
                <CardTitle>Career Intelligence</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription>
                  Track applications, monitor success rates, and get AI-powered insights to continuously improve your job search strategy and land offers faster.
                </CardDescription>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center mb-4">
                  <Globe className="w-6 h-6 text-primary" />
                </div>
                <CardTitle>Personal Microsite</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription>
                  Get your own professional website with a personalized subdomain. Showcase your portfolio, track visitors, and establish your online presence instantly.
                </CardDescription>
              </CardContent>
            </Card>
          </div>
        </section>

        {/* Extension Workflow Section */}
        <section className="bg-muted/30 py-16">
          <div className="container mx-auto px-4">
            <div className="text-center mb-12">
              <h2 className="text-3xl font-bold text-foreground mb-4">Experience Seamless Job Board Integration</h2>
              <p className="text-muted-foreground max-w-2xl mx-auto">
                Our intelligent browser extension transforms how you interact with job boards, providing real-time assistance as you browse and apply.
              </p>
            </div>
            <div className="grid md:grid-cols-3 gap-8 max-w-4xl mx-auto">
              <div className="text-center">
                <div className="w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-primary font-bold text-xl">1</span>
                </div>
                <h3 className="text-lg font-semibold mb-2">Browse & Analyze</h3>
                <p className="text-sm text-muted-foreground">
                  Visit any job posting on Indeed, LinkedIn, or company websites. Our extension instantly analyzes requirements and shows your compatibility score.
                </p>
              </div>
              <div className="text-center">
                <div className="w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-primary font-bold text-xl">2</span>
                </div>
                <h3 className="text-lg font-semibold mb-2">Generate & Optimize</h3>
                <p className="text-sm text-muted-foreground">
                  Click "Generate Tailored CV" and watch as AI creates a perfectly optimized resume for that specific role, highlighting relevant skills and experience.
                </p>
              </div>
              <div className="text-center">
                <div className="w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-primary font-bold text-xl">3</span>
                </div>
                <h3 className="text-lg font-semibold mb-2">Apply Instantly</h3>
                <p className="text-sm text-muted-foreground">
                  Auto-fill application forms with optimized data, attach your tailored CV, and submit—all without leaving the job posting page.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="container mx-auto px-4 py-16">
          <Card className="text-center p-8">
            <CardHeader>
              <CardTitle className="text-3xl">Ready to Accelerate Your Career?</CardTitle>
              <CardDescription className="text-lg">
                Join thousands of professionals who have landed their dream jobs 10x faster with Agent CV's complete career acceleration suite.
              </CardDescription>
            </CardHeader>
            <CardContent>
              {session?.user ? (
                <div className="flex flex-col items-center gap-4">
                  <p className="text-lg">
                    Welcome back, {session.user.name}!
                  </p>
                  <div className="flex gap-4">
                    <Link href="/dashboard">
                      <Button size="lg">
                        Continue Building
                      </Button>
                    </Link>
                    <Link href="/templates">
                      <Button size="lg" variant="outline">
                        Browse Templates
                      </Button>
                    </Link>
                  </div>
                  <Link href="/api/auth/signout">
                    <Button variant="ghost" size="sm">
                      Sign Out
                    </Button>
                  </Link>
                </div>
              ) : (
                <div className="flex flex-col sm:flex-row gap-4 justify-center">
                  <Link href="/auth/signup">
                    <Button size="lg">
                      Get Started Free
                    </Button>
                  </Link>
                  <Link href="/auth/signin">
                    <Button size="lg" variant="outline">
                      Sign In
                    </Button>
                  </Link>
                </div>
              )}
            </CardContent>
          </Card>
        </section>

        {/* Footer */}
        <footer className="border-t border-border bg-card mt-16">
          <div className="container mx-auto px-4 py-8">
            <div className="flex flex-col md:flex-row justify-between items-center">
              <div className="flex items-center space-x-2 mb-4 md:mb-0">
                <div className="w-6 h-6 bg-primary rounded flex items-center justify-center">
                  <span className="text-primary-foreground font-bold text-xs">AI</span>
                </div>
                <span className="font-bold text-foreground">Agent CV</span>
              </div>
              <div className="flex items-center space-x-6 text-sm text-muted-foreground">
                <Link href="/about" className="hover:text-foreground">About</Link>
                <Link href="/pricing" className="hover:text-foreground">Pricing</Link>
                <Link href="/templates" className="hover:text-foreground">Templates</Link>
                <span>© 2024 Agent CV</span>
              </div>
            </div>
          </div>
        </footer>
      </div>
    </HydrateClient>
  );
}