import Link from "next/link";
import { Button } from "@agentic-applications/ui";
import { ArrowLeftIcon } from "@heroicons/react/24/outline";

export default function AboutPage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-gradient-to-b from-[#2e026d] to-[#15162c] text-white">
      <div className="container flex flex-col items-center justify-center gap-12 px-4 py-16 max-w-4xl">
        <Link
          href="/"
          className="absolute top-8 left-8 flex items-center gap-2 text-white/60 hover:text-white transition-colors"
        >
          <ArrowLeftIcon className="w-4 h-4" />
          Back to Home
        </Link>

        <div className="text-center">
          <h1 className="text-5xl font-extrabold tracking-tight sm:text-[5rem] mb-8">
            About <span className="text-[hsl(280,100%,70%)]">ResumeGen</span>
          </h1>
          
          <div className="text-left space-y-6 text-lg text-white/90 max-w-3xl">
            <p>
              ResumeGen is an AI-powered resume builder designed to help job seekers create 
              professional, tailored resumes that stand out in today's competitive job market.
            </p>
            
            <p>
              Our platform combines the power of artificial intelligence with professional 
              design templates to ensure your resume not only looks great but also passes 
              through Applicant Tracking Systems (ATS) used by most employers.
            </p>
            
            <h2 className="text-2xl font-bold text-[hsl(280,100%,70%)] mt-8 mb-4">
              What Makes Us Different
            </h2>
            
            <ul className="space-y-4">
              <li className="flex items-start gap-3">
                <span className="text-[hsl(280,100%,70%)] text-xl">•</span>
                <div>
                  <strong className="text-white">AI-Powered Personalization:</strong> Our AI analyzes 
                  job descriptions and tailors your resume content to match specific roles.
                </div>
              </li>
              <li className="flex items-start gap-3">
                <span className="text-[hsl(280,100%,70%)] text-xl">•</span>
                <div>
                  <strong className="text-white">ATS-Optimized Templates:</strong> All our templates 
                  are tested to ensure they pass through Applicant Tracking Systems.
                </div>
              </li>
              <li className="flex items-start gap-3">
                <span className="text-[hsl(280,100%,70%)] text-xl">•</span>
                <div>
                  <strong className="text-white">Professional Design:</strong> Created by experienced 
                  designers to make the best first impression.
                </div>
              </li>
            </ul>
          </div>
        </div>
        
        <div className="flex flex-col sm:flex-row gap-4 mt-8">
          <Link href="/api/auth/signin">
            <Button className="bg-[hsl(280,100%,70%)] hover:bg-[hsl(280,100%,60%)] text-white px-8 py-3">
              Get Started Today
            </Button>
          </Link>
          <Link href="/">
            <Button variant="outline" className="border-white/20 text-white hover:bg-white/10 px-8 py-3">
              Learn More
            </Button>
          </Link>
        </div>
      </div>
    </main>
  );
}