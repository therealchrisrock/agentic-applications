import { type Metadata } from "next";
import { SiteHeader } from "~/components/site-header";
import { SiteFooter } from "~/components/site-footer";

export const metadata: Metadata = {
  title: "Pricing Plans - Agent CV | Choose Your Career Acceleration Plan",
  description: "Flexible pricing plans for every career stage. From free starter plan to enterprise solutions. Unlimited AI CV generation, browser extension, microsites & more. Start free today.",
  openGraph: {
    title: "Pricing Plans - Agent CV | Choose Your Career Acceleration Plan",
    description: "Flexible pricing plans for every career stage. From free starter plan to enterprise solutions. Unlimited AI CV generation, browser extension, microsites & more. Start free today.",
    url: "https://agentcv.com/pricing",
  },
  twitter: {
    title: "Pricing Plans - Agent CV | Choose Your Career Acceleration Plan", 
    description: "Flexible pricing plans for every career stage. From free starter plan to enterprise solutions. Unlimited AI CV generation, browser extension, microsites & more.",
  },
};

export default function PricingLayout({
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