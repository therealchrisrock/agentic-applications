import { redirect } from "next/navigation";
import { type Metadata } from "next";
import { auth } from "~/server/auth";

export const metadata: Metadata = {
  title: "Welcome - Agent CV | Getting Started",
  description: "Complete your profile setup and start building professional resumes with AI assistance.",
  robots: {
    index: false,
    follow: false,
  },
};

export default async function WelcomeLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const session = await auth();

  if (!session) {
    redirect("/auth/signin");
  }

  return <>{children}</>;
}