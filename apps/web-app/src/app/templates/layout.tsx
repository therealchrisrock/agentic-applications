import { type Metadata } from "next";

export const metadata: Metadata = {
  title: "Resume Templates - Agent CV | Professional CV Templates & Designs",
  description: "Browse our collection of ATS-friendly resume templates designed by career experts. Choose from modern, professional, and industry-specific designs to create your perfect CV.",
  openGraph: {
    title: "Resume Templates - Agent CV | Professional CV Templates & Designs",
    description: "Browse our collection of ATS-friendly resume templates designed by career experts. Choose from modern, professional, and industry-specific designs to create your perfect CV.",
    url: "https://agentcv.com/templates",
  },
  twitter: {
    title: "Resume Templates - Agent CV | Professional CV Templates & Designs",
    description: "Browse our collection of ATS-friendly resume templates designed by career experts. Choose from modern, professional, and industry-specific designs.",
  },
};

export default function TemplatesLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}