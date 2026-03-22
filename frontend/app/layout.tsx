import type { Metadata } from "next";
import { fontSyne, fontDmSans, fontMono } from "@/lib/fonts";
import "./globals.css";
import CustomCursor from "@/components/layout/CustomCursor";
import BackgroundEffects from "@/components/layout/BackgroundEffects";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";

export const metadata: Metadata = {
  title: "Draftly AI - Automated Code Review & Multimodal RAG",
  description: "The ultimate platform unifying deep AST code reviews and multimodal RAG hybrid search.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`dark ${fontSyne.variable} ${fontDmSans.variable} ${fontMono.variable} antialiased`}
      suppressHydrationWarning
    >
      <body className="min-h-full flex flex-col cursor-none">
        <BackgroundEffects />
        <CustomCursor />
        <Navbar />
        <main className="flex-1">
          {children}
        </main>
        <Footer />
      </body>
    </html>
  );
}
