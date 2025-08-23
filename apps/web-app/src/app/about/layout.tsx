import { type Metadata } from "next";
import { SiteHeader } from "~/components/site-header";
import { SiteFooter } from "~/components/site-footer";

export const metadata: Metadata = {
  title: "About Agent CV - AI-Powered Career Acceleration Platform",
  description: "Learn how Agent CV revolutionizes job searching with AI-powered resume building, intelligent browser extension, and career acceleration tools. Discover our mission to help professionals land dream jobs faster.",
  openGraph: {
    title: "About Agent CV - AI-Powered Career Acceleration Platform",
    description: "Learn how Agent CV revolutionizes job searching with AI-powered resume building, intelligent browser extension, and career acceleration tools. Discover our mission to help professionals land dream jobs faster.",
    url: "https://agentcv.com/about",
  },
  twitter: {
    title: "About Agent CV - AI-Powered Career Acceleration Platform",
    description: "Learn how Agent CV revolutionizes job searching with AI-powered resume building, intelligent browser extension, and career acceleration tools.",
  },
};

export default function AboutLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-background">
      <SiteHeader />
      <main>
        {children}
      </main>
      <SiteFooter />
    </div>
  );
}