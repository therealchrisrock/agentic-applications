import Link from "next/link";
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
import { Sparkles, TrendingUp, Clock, User } from "lucide-react";

import { auth } from "~/server/auth";
import { api, HydrateClient } from "~/trpc/server";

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
              <span className="text-xl font-bold text-foreground">ResumeGen</span>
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
            AI-Powered Resume Builder
          </Badge>
          <h1 className="text-4xl md:text-6xl font-bold text-foreground mb-6">
            Build Resumes That Get You <span className="text-primary">Hired</span>
          </h1>
          <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto">
            Create professional, ATS-friendly resumes in minutes with our AI-powered platform. Stand out from the crowd
            with personalized content and modern templates.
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
                    Start Building Free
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
            <h2 className="text-3xl font-bold text-foreground mb-4">Why Choose AI ResumeGen?</h2>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              Our platform combines cutting-edge AI with professional design to help you create resumes that stand out in
              today&apos;s competitive job market.
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            <Card>
              <CardHeader>
                <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center mb-4">
                  <Sparkles className="w-6 h-6 text-primary" />
                </div>
                <CardTitle>AI-Powered Content</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription>
                  Generate compelling bullet points and descriptions tailored to your industry and experience level with
                  advanced AI technology.
                </CardDescription>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <div className="w-12 h-12 bg-accent/10 rounded-lg flex items-center justify-center mb-4">
                  <TrendingUp className="w-6 h-6 text-accent" />
                </div>
                <CardTitle>ATS Optimization</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription>
                  Ensure your resume passes Applicant Tracking Systems with our ATS-friendly templates and keyword
                  optimization features.
                </CardDescription>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center mb-4">
                  <Clock className="w-6 h-6 text-primary" />
                </div>
                <CardTitle>Quick & Easy</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription>
                  Build professional resumes in minutes, not hours. Our intuitive interface makes resume creation fast and
                  effortless.
                </CardDescription>
              </CardContent>
            </Card>
          </div>
        </section>

        {/* CTA Section */}
        <section className="container mx-auto px-4 py-16">
          <Card className="text-center p-8">
            <CardHeader>
              <CardTitle className="text-3xl">Ready to Build Your Perfect Resume?</CardTitle>
              <CardDescription className="text-lg">
                Join thousands of job seekers who have landed their dream jobs with AI ResumeGen.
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
                <span className="font-bold text-foreground">ResumeGen</span>
              </div>
              <div className="flex items-center space-x-6 text-sm text-muted-foreground">
                <Link href="/about" className="hover:text-foreground">About</Link>
                <Link href="/pricing" className="hover:text-foreground">Pricing</Link>
                <Link href="/templates" className="hover:text-foreground">Templates</Link>
                <span>© 2024 ResumeGen</span>
              </div>
            </div>
          </div>
        </footer>
      </div>
    </HydrateClient>
  );
}