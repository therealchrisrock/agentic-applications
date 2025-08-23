import Link from "next/link";
import { Button, Avatar, AvatarFallback, AvatarImage } from "@agentic-applications/ui";
import { User } from "lucide-react";
import { auth } from "~/server/auth";

export async function SiteHeader() {
  const session = await auth();

  return (
    <header className="border-b border-border bg-card">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <Link href="/" className="flex items-center space-x-2">
          <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
            <span className="text-primary-foreground font-bold text-sm">AI</span>
          </div>
          <span className="text-xl font-bold text-foreground">Agent CV</span>
        </Link>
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
  );
}