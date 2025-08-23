import { redirect } from "next/navigation";
import { type Metadata } from "next";
import { auth } from "~/server/auth";
import { AuthenticatedFooter } from "~/components/authenticated-footer";

export const metadata: Metadata = {
  title: "Dashboard - Agent CV | Your Career Command Center",
  description: "Track your job search progress, manage AI-generated resumes, monitor application performance, and accelerate your career with intelligent insights and analytics.",
  openGraph: {
    title: "Dashboard - Agent CV | Your Career Command Center",
    description: "Track your job search progress, manage AI-generated resumes, monitor application performance, and accelerate your career with intelligent insights and analytics.",
    url: "https://agentcv.com/dashboard",
  },
  twitter: {
    title: "Dashboard - Agent CV | Your Career Command Center",
    description: "Track your job search progress, manage AI-generated resumes, monitor application performance, and accelerate your career.",
  },
  robots: {
    index: false,
    follow: false,
  },
};

export default async function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const session = await auth();

  if (!session) {
    redirect("/auth/signin");
  }

  return (
    <>
      {children}
      <AuthenticatedFooter />
    </>
  );
}