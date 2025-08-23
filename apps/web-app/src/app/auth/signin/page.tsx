import Link from "next/link";
import { type Metadata } from "next";
import { SignInForm } from "../_components/signin-form";

export const metadata: Metadata = {
  title: "Sign In - Agent CV | Access Your Career Acceleration Tools",
  description: "Sign in to Agent CV to access AI-powered resume builder, intelligent browser extension, job tracking, and career acceleration tools. Continue building your path to success.",
  openGraph: {
    title: "Sign In - Agent CV | Access Your Career Acceleration Tools",
    description: "Sign in to Agent CV to access AI-powered resume builder, intelligent browser extension, job tracking, and career acceleration tools. Continue building your path to success.",
    url: "https://agentcv.com/auth/signin",
  },
  twitter: {
    title: "Sign In - Agent CV | Access Your Career Acceleration Tools",
    description: "Sign in to Agent CV to access AI-powered resume builder, intelligent browser extension, job tracking, and career acceleration tools.",
  },
  robots: {
    index: false,
    follow: false,
  },
};

export default function SignInPage() {
  return (
    <div className="min-h-screen grid lg:grid-cols-2">
      {/* Left side - Image */}
      <div className="hidden lg:block relative bg-muted">
        <img
          src="/agent-cv-social-share.png"
          alt="Agent CV - AI-Powered Resume Builder"
          className="absolute inset-0 h-full w-full object-cover"
        />
      </div>

      {/* Right side - Form */}
      <div className="flex items-center justify-center px-6 py-12 lg:px-8">
        <div className="w-full max-w-sm space-y-6">
          {/* Mobile logo/header */}
          <div className="lg:hidden text-center mb-8">
            <div className="flex items-center justify-center space-x-2 mb-4">
              <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
                <span className="text-primary-foreground font-bold text-sm">AI</span>
              </div>
              <span className="text-xl font-bold">Agent CV</span>
            </div>
            <h1 className="text-2xl font-bold">Welcome Back</h1>
            <p className="text-muted-foreground">Sign in to your account</p>
          </div>

          <SignInForm />
          
          <div className="text-center space-y-4">
            <p className="text-sm text-muted-foreground">
              Don't have an account?{" "}
              <Link href="/auth/signup" className="text-primary hover:underline font-medium">
                Sign up
              </Link>
            </p>
            <p className="text-sm text-muted-foreground">
              <Link href="/" className="text-primary hover:underline font-medium">
                ← Back to home
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}