import Link from "next/link";
import { type Metadata } from "next";
import { SignUpForm } from "../_components/signup-form";

export const metadata: Metadata = {
  title: "Sign Up - Agent CV | Start Your Career Acceleration Journey",
  description: "Join thousands of professionals who've landed their dream jobs 10x faster. Get free access to AI resume builder, intelligent browser extension, and career acceleration tools.",
  openGraph: {
    title: "Sign Up - Agent CV | Start Your Career Acceleration Journey",
    description: "Join thousands of professionals who've landed their dream jobs 10x faster. Get free access to AI resume builder, intelligent browser extension, and career acceleration tools.",
    url: "https://agentcv.com/auth/signup",
  },
  twitter: {
    title: "Sign Up - Agent CV | Start Your Career Acceleration Journey",
    description: "Join thousands of professionals who've landed their dream jobs 10x faster. Get free access to AI resume builder and career acceleration tools.",
  },
  robots: {
    index: false,
    follow: false,
  },
};

export default function SignUpPage() {
  return (
    <div className="min-h-screen grid lg:grid-cols-2">
      {/* Left side - Form */}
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
            <h1 className="text-2xl font-bold">Start Your Journey</h1>
            <p className="text-muted-foreground">Create your account</p>
          </div>

          <SignUpForm />
          
          <div className="text-center space-y-4">
            <p className="text-sm text-muted-foreground">
              Already have an account?{" "}
              <Link href="/auth/signin" className="text-primary hover:underline font-medium">
                Sign in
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

      {/* Right side - Image */}
      <div className="hidden lg:block relative bg-muted">
        <img
          src="/agent-cv-social-share.png"
          alt="Agent CV - AI-Powered Resume Builder"
          className="absolute inset-0 h-full w-full object-cover"
        />
      </div>
    </div>
  );
}