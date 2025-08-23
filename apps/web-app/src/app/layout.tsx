import "~/styles/globals.css";

import { type Metadata, type Viewport } from "next";
import { Geist } from "next/font/google";

import { TRPCReactProvider } from "~/trpc/react";

export const metadata: Metadata = {
  title: "Agent CV - AI-Powered Resume Builder",
  description: "Create professional resumes with AI assistance and job market intelligence. Build standout resumes that get noticed by employers and pass ATS systems.",
  keywords: "resume builder, AI resume, job application, career tools, ATS optimization, professional resume, CV maker",
  authors: [{ name: "Agent CV" }],
  creator: "Agent CV",
  publisher: "Agent CV",
  formatDetection: {
    email: false,
    address: false,
    telephone: false,
  },
  icons: [
    { rel: "icon", url: "/favicon-16x16.png", sizes: "16x16", type: "image/png" },
    { rel: "icon", url: "/favicon-32x32.png", sizes: "32x32", type: "image/png" },
    { rel: "apple-touch-icon", url: "/apple-touch-icon.png", sizes: "180x180" },
    { rel: "icon", url: "/favicon.ico" },
  ],
  manifest: "/manifest.webmanifest",
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "https://agentcv.com",
    siteName: "Agent CV",
    title: "Agent CV - AI-Powered Resume Builder",
    description: "Create professional resumes with AI assistance and job market intelligence. Build standout resumes that get noticed by employers and pass ATS systems.",
    images: [
      {
        url: "/og-image.png",
        width: 1200,
        height: 630,
        alt: "Agent CV - AI-Powered Resume Builder",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    site: "@agentcv",
    creator: "@agentcv",
    title: "Agent CV - AI-Powered Resume Builder",
    description: "Create professional resumes with AI assistance and job market intelligence. Build standout resumes that get noticed by employers.",
    images: ["/twitter-card.png"],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-video-preview": -1,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
};

export const viewport: Viewport = {
  themeColor: "#0f172a",
  width: "device-width",
  initialScale: 1,
  maximumScale: 1,
};

const geist = Geist({
  subsets: ["latin"],
  variable: "--font-geist-sans",
});

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={`${geist.variable}`}>
      <body>
        <TRPCReactProvider>{children}</TRPCReactProvider>
        <script src="/extension-auth.js" defer />
      </body>
    </html>
  );
}
