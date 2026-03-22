"use client";
import { useState } from "react";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Check } from "lucide-react";

export default function Pricing() {
  const [annual, setAnnual] = useState(false);

  return (
    <section id="pricing" className="py-32 relative z-10 px-6 max-w-7xl mx-auto">
      <div className="flex flex-col items-center mb-16 text-center">
        <h2 className="font-syne text-4xl md:text-5xl font-bold text-[var(--text-primary)]">
          Simple, Transparent <span className="bg-gradient-to-r from-[var(--accent-primary)] to-[var(--accent-secondary)] bg-clip-text text-transparent">Pricing</span>
        </h2>
        
        {/* Toggle */}
        <div className="mt-10 flex items-center p-1 rounded-full bg-[rgba(255,255,255,0.02)] border border-[var(--border-subtle)] relative">
          <button 
            onClick={() => setAnnual(false)}
            className={`relative w-28 py-2 text-sm font-dm-sans z-10 transition-colors ${!annual ? "text-white" : "text-[var(--text-secondary)] hover:text-white"}`}
            data-cursor="pointer"
          >
            Monthly
          </button>
          <button 
            onClick={() => setAnnual(true)}
            className={`relative w-28 py-2 text-sm font-dm-sans z-10 transition-colors ${annual ? "text-white" : "text-[var(--text-secondary)] hover:text-white"}`}
            data-cursor="pointer"
          >
            Annually <span className="absolute -top-3 -right-2 text-[10px] text-[var(--accent-gold)] bg-[var(--accent-gold)]/10 px-2 py-0.5 rounded-full border border-[var(--accent-gold)]/20">-20%</span>
          </button>
          
          <motion.div 
            className="absolute h-[calc(100%-8px)] w-28 top-1 rounded-full bg-[var(--bg-surface)] border border-[var(--border-subtle)] shadow-md z-0"
            animate={{ x: annual ? 112 : 0 }}
            transition={{ type: "spring", stiffness: 400, damping: 30 }}
          />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 items-center max-w-5xl mx-auto">
        {/* Starter */}
        <div className="rounded-3xl border border-[var(--border-subtle)] bg-[rgba(255,255,255,0.01)] p-8 flex flex-col">
          <h3 className="font-syne text-xl text-[var(--text-primary)] mb-2">Starter</h3>
          <p className="font-dm-sans text-sm text-[var(--text-secondary)] mb-6">Perfect for side projects and individual developers.</p>
          <div className="font-syne text-4xl font-bold text-white mb-2">${annual ? "0" : "0"}<span className="text-lg text-[var(--text-muted)] font-normal">/mo</span></div>
          <Button variant="outline" className="mt-6 mb-8 w-full border-[var(--border-subtle)] bg-transparent text-white hover:bg-[var(--bg-surface)]" data-cursor="pointer">Get Started Free</Button>
          <ul className="flex flex-col gap-4 text-sm font-dm-sans text-[var(--text-secondary)]">
            {["Up to 50 PR Reviews/mo", "Basic Vector Storage (1GB)", "Community Support", "Standard Latency"].map((f, i) => (
              <li key={i} className="flex items-center gap-3"><Check size={16} className="text-[var(--accent-secondary)]" /> {f}</li>
            ))}
          </ul>
        </div>

        {/* Pro */}
        <div className="relative rounded-3xl border border-[var(--accent-primary)] bg-gradient-to-b from-[var(--bg-surface)] to-[rgba(108,71,255,0.05)] p-8 flex flex-col shadow-[var(--glow-violet)] md:scale-105 z-10">
          <div className="absolute -top-4 left-1/2 -translate-x-1/2 bg-gradient-to-r from-[var(--accent-primary)] to-[var(--accent-secondary)] text-white font-syne text-[11px] font-bold tracking-widest uppercase px-4 py-1 rounded-full">
            Most Popular
          </div>
          <h3 className="font-syne text-xl text-[var(--text-primary)] mb-2">Pro</h3>
          <p className="font-dm-sans text-sm text-[var(--text-secondary)] mb-6">For scaling startups and active engineering teams.</p>
          <div className="font-syne text-4xl font-bold text-white mb-2">${annual ? "49" : "59"}<span className="text-lg text-[var(--text-muted)] font-normal">/mo</span></div>
          <Button className="mt-6 mb-8 w-full bg-gradient-to-r from-[var(--accent-primary)] to-[var(--accent-secondary)] border-none text-white hover:shadow-[var(--glow-violet)]" data-cursor="pointer">Start 14-Day Trial</Button>
          <ul className="flex flex-col gap-4 text-sm font-dm-sans text-[var(--text-primary)]">
            {["Up to 5,000 PR Reviews/mo", "Advanced Vector DB (100GB)", "Bandit Security Scans", "Multimodal RAG Ingestion", "Priority Email Support"].map((f, i) => (
              <li key={i} className="flex items-center gap-3"><Check size={16} className="text-[var(--accent-primary)]" /> {f}</li>
            ))}
          </ul>
        </div>

        {/* Enterprise */}
        <div className="rounded-3xl border border-[var(--border-subtle)] bg-[rgba(255,255,255,0.01)] p-8 flex flex-col">
          <h3 className="font-syne text-xl text-[var(--text-primary)] mb-2">Enterprise</h3>
          <p className="font-dm-sans text-sm text-[var(--text-secondary)] mb-6">Custom infrastructure for large applications.</p>
          <div className="font-syne text-4xl font-bold text-white mb-2">Custom</div>
          <Button variant="outline" className="mt-6 mb-8 w-full border-[var(--border-subtle)] bg-transparent text-white hover:bg-[var(--bg-surface)] hover:text-white" data-cursor="pointer">Contact Sales</Button>
          <ul className="flex flex-col gap-4 text-sm font-dm-sans text-[var(--text-secondary)]">
            {["Unlimited AST Parsing", "Dedicated GPU Clusters", "On-Premise Deployment", "SOC2 Type II Certified", "SLA 99.99% Guaranteed"].map((f, i) => (
              <li key={i} className="flex items-center gap-3"><Check size={16} className="text-gray-500" /> {f}</li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
