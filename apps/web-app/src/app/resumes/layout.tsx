import { redirect } from "next/navigation";
import { type Metadata } from "next";
import { auth } from "~/server/auth";
import { AuthenticatedFooter } from "~/components/authenticated-footer";

export const metadata: Metadata = {
  title: "My Resumes - Agent CV | Manage Your AI-Generated CVs",
  description: "View, edit, and manage all your AI-generated resumes. Track performance, download in multiple formats, and optimize your CVs for different job applications.",
  openGraph: {
    title: "My Resumes - Agent CV | Manage Your AI-Generated CVs",
    description: "View, edit, and manage all your AI-generated resumes. Track performance, download in multiple formats, and optimize your CVs for different job applications.",
    url: "https://agentcv.com/resumes",
  },
  twitter: {
    title: "My Resumes - Agent CV | Manage Your AI-Generated CVs",
    description: "View, edit, and manage all your AI-generated resumes. Track performance, download in multiple formats, and optimize your CVs.",
  },
  robots: {
    index: false,
    follow: false,
  },
};

export default async function ResumesLayout({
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