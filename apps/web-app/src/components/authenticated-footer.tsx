import Link from "next/link";
import { signOut } from "~/server/auth";
import { Button } from "@agentic-applications/ui";

export function AuthenticatedFooter() {
  return (
    <footer className="border-t border-border bg-card mt-16">
      <div className="container mx-auto px-4 py-8">
        <div className="flex flex-col md:flex-row justify-between items-center">
          <div className="flex items-center space-x-2 mb-4 md:mb-0">
            <div className="w-6 h-6 bg-primary rounded flex items-center justify-center">
              <span className="text-primary-foreground font-bold text-xs">AI</span>
            </div>
            <span className="font-bold text-foreground">Agent CV</span>
          </div>
          <div className="flex items-center space-x-6 text-sm">
            <div className="flex items-center space-x-6 text-muted-foreground">
              <Link href="/dashboard" className="hover:text-foreground">Dashboard</Link>
              <Link href="/resumes" className="hover:text-foreground">Resumes</Link>
              <Link href="/templates" className="hover:text-foreground">Templates</Link>
              <Link href="/profile" className="hover:text-foreground">Profile</Link>
              <span>© 2024 Agent CV</span>
            </div>
            <form
              action={async () => {
                "use server";
                await signOut({ redirectTo: "/" });
              }}
            >
              <Button type="submit" variant="ghost" size="sm">
                Sign Out
              </Button>
            </form>
          </div>
        </div>
      </div>
    </footer>
  );
}