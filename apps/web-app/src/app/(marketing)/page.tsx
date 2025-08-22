import Link from "next/link";
import { Button } from "@agentic-applications/ui";
import { UserCircleIcon, DocumentTextIcon, BriefcaseIcon } from "@heroicons/react/24/outline";

import { auth } from "~/server/auth";
import { api, HydrateClient } from "~/trpc/server";

export default async function Home() {
  const session = await auth();

  if (session?.user) {
    void api.profile.get.prefetch();
  }


  return (
    <HydrateClient>
      <main className="flex min-h-screen flex-col bg-gradient-to-b from-[#2e026d] to-[#15162c] text-white">
        {/* Navigation Header */}
        <nav className="w-full p-6">
          <div className="container mx-auto flex justify-between items-center">
            <div className="text-xl font-bold">
              Resume <span className="text-[hsl(280,100%,70%)]">Builder</span>
            </div>
            <div className="hidden md:flex gap-6">
              <Link href="/about" className="text-white/80 hover:text-white transition-colors">
                About
              </Link>
              <Link href="/pricing" className="text-white/80 hover:text-white transition-colors">
                Pricing
              </Link>
              {session ? (
                <Link href="/dashboard?app=true" className="text-[hsl(280,100%,70%)] hover:text-[hsl(280,100%,60%)] transition-colors">
                  Go to App
                </Link>
              ) : (
                <Link href="/api/auth/signin" className="text-[hsl(280,100%,70%)] hover:text-[hsl(280,100%,60%)] transition-colors">
                  Sign In
                </Link>
              )}
            </div>
          </div>
        </nav>

        <div className="flex-1 flex flex-col items-center justify-center">
          <div className="container flex flex-col items-center justify-center gap-12 px-4 py-16">
          <h1 className="text-5xl font-extrabold tracking-tight sm:text-[5rem]">
            Resume <span className="text-[hsl(280,100%,70%)]">Builder</span>
          </h1>
          <p className="text-xl text-white/80 text-center max-w-3xl">
            Create professional resumes with AI-powered personalization. 
            Build your profile once and generate tailored resumes for any job.
          </p>

          {!session ? (
            <>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-3 md:gap-8">
                <div className="flex flex-col gap-4 rounded-xl bg-white/10 p-6 hover:bg-white/20 transition-colors">
                  <UserCircleIcon className="w-12 h-12 text-[hsl(280,100%,70%)]" />
                  <h3 className="text-xl font-bold">Build Your Profile</h3>
                  <div className="text-base">
                    Create a comprehensive profile with your experience, education, and skills.
                  </div>
                </div>
                <div className="flex flex-col gap-4 rounded-xl bg-white/10 p-6 hover:bg-white/20 transition-colors">
                  <DocumentTextIcon className="w-12 h-12 text-[hsl(280,100%,70%)]" />
                  <h3 className="text-xl font-bold">Generate Resumes</h3>
                  <div className="text-base">
                    Choose from professional templates and create polished resumes instantly.
                  </div>
                </div>
                <div className="flex flex-col gap-4 rounded-xl bg-white/10 p-6 hover:bg-white/20 transition-colors">
                  <BriefcaseIcon className="w-12 h-12 text-[hsl(280,100%,70%)]" />
                  <h3 className="text-xl font-bold">AI Personalization</h3>
                  <div className="text-base">
                    Tailor your resume to specific job postings with AI-powered optimization.
                  </div>
                </div>
              </div>
              
              <div className="flex flex-col items-center gap-4">
                <Link
                  href="/api/auth/signin"
                  className="rounded-full bg-[hsl(280,100%,70%)] px-10 py-3 font-semibold text-white no-underline transition hover:bg-[hsl(280,100%,60%)]"
                >
                  Get Started
                </Link>
                <p className="text-white/60 text-sm">
                  Sign in to create your professional resume
                </p>
              </div>
            </>
          ) : (
            <>
              <div className="flex flex-col items-center gap-4">
                <p className="text-2xl text-white">
                  Welcome back, {session.user?.name}!
                </p>
                
                <div className="flex gap-4">
                  <Link href="/dashboard?app=true">
                    <Button className="bg-[hsl(280,100%,70%)] hover:bg-[hsl(280,100%,60%)] text-white">
                      <UserCircleIcon className="w-5 h-5 mr-2" />
                      Go to Dashboard
                    </Button>
                  </Link>
                  <Link href="/templates?app=true">
                    <Button variant="outline" className="border-white/20 text-white hover:bg-white/10">
                      <DocumentTextIcon className="w-5 h-5 mr-2" />
                      Browse Templates
                    </Button>
                  </Link>
                </div>

                <Link
                  href="/api/auth/signout"
                  className="text-white/60 hover:text-white transition-colors text-sm"
                >
                  Sign out
                </Link>
              </div>
            </>
          )}
        </div>
      </main>
    </HydrateClient>
  );
}
