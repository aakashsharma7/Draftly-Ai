"use client";
import React, { useEffect, useState } from "react";

const testimonials = [
  { quote: "The tree-sitter AST parser caught a critical SQL injection that our senior reviewers missed. Incredible.", name: "Sarah Jenkins", title: "Backend Lead at Nexus" },
  { quote: "Whisper integration means I can literally speak my architecture diagrams into the RAG engine and query them alongside my code.", name: "David Chen", title: "Principal Architect at Quantum" },
  { quote: "Draftly AI's hybrid dense and sparse search returns exact code snippets instead of hallucinated garbage.", name: "Elena Rodriguez", title: "Senior SWE at Acme" },
  { quote: "Integrating the GitHub webhook took 2 minutes. Now every PR gets a comprehensive vulnerability scan before merge.", name: "Marcus Johnson", title: "DevOps Engineer at Echo" }
];

export default function Testimonials() {
  const [start, setStart] = useState(false);
  useEffect(() => { setStart(true); }, []);

  return (
    <section id="testimonials" className="py-32 relative overflow-hidden xl:max-w-[1400px] mx-auto border-y border-[hidden]">
      <div className="flex flex-col items-center mb-16 text-center px-6">
        <h2 className="font-syne text-4xl md:text-5xl font-bold text-[var(--text-primary)]">Loved by Builders</h2>
      </div>

      <div className="relative z-20 flex w-full flex-col overflow-hidden [mask-image:linear-gradient(to_right,transparent,white_5%,white_95%,transparent)]">
        <ul className={`flex min-w-full shrink-0 gap-6 py-4 w-max ${start ? "animate-scroll" : ""}`}
            style={{ animation: "scroll 40s linear infinite" }}>
          {[...testimonials, ...testimonials, ...testimonials].map((item, idx) => (
            <li key={idx} className="relative w-[350px] max-w-full shrink-0 flex-col justify-between rounded-2xl border border-[var(--border-subtle)] bg-[rgba(255,255,255,0.02)] p-8 shadow-xl backdrop-blur-sm md:w-[450px] flex">
              <div>
                <div className="mb-6 flex gap-1 text-[var(--accent-gold)]">
                  {[...Array(5)].map((_, i) => <span key={i}>★</span>)}
                </div>
                <p className="text-lg leading-relaxed text-[var(--text-primary)] font-dm-sans">"{item.quote}"</p>
              </div>
              <div className="mt-8 flex items-center gap-4">
                <div className="h-10 w-10 rounded-full bg-gradient-to-br from-[var(--accent-primary)] to-[var(--accent-secondary)] p-[1.5px]">
                   <div className="h-full w-full rounded-full bg-[var(--bg-elevated)]" />
                </div>
                <div className="flex flex-col">
                  <span className="font-syne font-medium text-[var(--text-primary)]">{item.name}</span>
                  <span className="text-sm text-[var(--text-muted)] font-dm-sans">{item.title}</span>
                </div>
              </div>
            </li>
          ))}
        </ul>
      </div>
      <style jsx>{`
        @keyframes scroll {
          to { transform: translate(calc(-50% - 12px)); }
        }
      `}</style>
    </section>
  );
}
