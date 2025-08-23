import { redirect } from "next/navigation";
import { type Metadata } from "next";
import { auth } from "~/server/auth";
import { AuthenticatedFooter } from "~/components/authenticated-footer";

export const metadata: Metadata = {
  title: "Resume Builder - Agent CV | AI-Powered CV Creation & Optimization",
  description: "Create and customize professional resumes with AI assistance. Choose from templates, optimize for ATS systems, and build standout CVs that get you noticed by employers.",
  openGraph: {
    title: "Resume Builder - Agent CV | AI-Powered CV Creation & Optimization",
    description: "Create and customize professional resumes with AI assistance. Choose from templates, optimize for ATS systems, and build standout CVs that get you noticed by employers.",
    url: "https://agentcv.com/builder",
  },
  twitter: {
    title: "Resume Builder - Agent CV | AI-Powered CV Creation & Optimization",
    description: "Create and customize professional resumes with AI assistance. Choose from templates, optimize for ATS systems, and build standout CVs.",
  },
  robots: {
    index: false,
    follow: false,
  },
};

export default async function BuilderLayout({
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