"use client";
import { Button } from "@/components/ui/button";

export default function CTABanner() {
  return (
    <section className="relative overflow-hidden border-t border-[var(--border-subtle)] bg-[#030305] py-32">
      {/* Background Orbs */}
      <div className="absolute top-1/2 left-1/4 h-[300px] w-[300px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-[var(--accent-primary)] opacity-20 blur-[100px] pointer-events-none" />
      <div className="absolute top-1/2 right-1/4 h-[300px] w-[300px] translate-x-1/2 -translate-y-1/2 rounded-full bg-[var(--accent-secondary)] opacity-10 blur-[100px] pointer-events-none" />
      
      <div className="relative z-10 mx-auto max-w-4xl px-6 text-center flex flex-col items-center">
        <h2 className="font-syne text-5xl md:text-6xl font-extrabold text-white mb-6 tracking-tight">
          Ready to supercharge your PRs?
        </h2>
        <p className="font-dm-sans text-xl text-[var(--text-secondary)] mb-10 max-w-2xl font-light">
          Connect your GitHub repository and let Draftly AI handle the heavy lifting for your engineering team.
        </p>
        
        <div className="flex flex-col sm:flex-row gap-4 w-full sm:w-auto">
          <Button className="h-14 px-8 rounded-xl bg-gradient-to-r from-[var(--accent-primary)] to-[var(--accent-secondary)] font-syne text-base text-white shadow-[var(--border-glow)] hover:shadow-[var(--glow-violet)] transition-shadow border-none" data-cursor="pointer">
            Install GitHub App
          </Button>
          <Button variant="outline" className="h-14 px-8 rounded-xl border-[var(--border-subtle)] bg-[rgba(255,255,255,0.03)] font-syne text-base text-white hover:bg-[rgba(255,255,255,0.08)] backdrop-blur-sm" data-cursor="pointer">
            Read Documentation
          </Button>
        </div>
      </div>
    </section>
  );
}
