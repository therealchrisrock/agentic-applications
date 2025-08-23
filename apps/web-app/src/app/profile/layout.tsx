import { redirect } from "next/navigation";
import { type Metadata } from "next";
import { auth } from "~/server/auth";
import { AuthenticatedFooter } from "~/components/authenticated-footer";

export const metadata: Metadata = {
  title: "Profile Management - Agent CV | Your Professional Profile & Settings",
  description: "Manage your professional profile, upload documents, configure AI settings, and customize your career acceleration tools for optimal job search results.",
  openGraph: {
    title: "Profile Management - Agent CV | Your Professional Profile & Settings",
    description: "Manage your professional profile, upload documents, configure AI settings, and customize your career acceleration tools for optimal job search results.",
    url: "https://agentcv.com/profile",
  },
  twitter: {
    title: "Profile Management - Agent CV | Your Professional Profile & Settings",
    description: "Manage your professional profile, upload documents, configure AI settings, and customize your career acceleration tools.",
  },
  robots: {
    index: false,
    follow: false,
  },
};

export default async function ProfileLayout({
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