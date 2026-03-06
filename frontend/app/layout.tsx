import type { Metadata } from "next";
import { Space_Grotesk, Source_Sans_3 } from "next/font/google";
import type { ReactNode } from "react";
import "./globals.css";
import { Navbar } from "@/components/navbar";

const heading = Space_Grotesk({ subsets: ["latin"], variable: "--font-heading" });
const body = Source_Sans_3({ subsets: ["latin"], variable: "--font-body" });

export const metadata: Metadata = {
  title: "Autonomous Financial Analyst",
  description: "Multi-agent stock memo generation with RAG and citations",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={`${heading.variable} ${body.variable}`}>
      <body className="min-h-screen bg-bg text-ink [font-family:var(--font-body)]">
        <div className="mx-auto max-w-7xl px-4 pb-10 md:px-8">
          <Navbar />
          {children}
        </div>
      </body>
    </html>
  );
}
