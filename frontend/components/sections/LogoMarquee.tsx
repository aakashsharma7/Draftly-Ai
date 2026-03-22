"use client";
import { motion } from "framer-motion";

const logos = [
  "Acme Corp", "Quantum", "Echo Valley", "Nexus", 
  "Globex", "Initech", "Soylent", "Umbrella"
];

export default function LogoMarquee() {
  return (
    <section className="border-y border-[var(--border-subtle)] bg-[var(--bg-surface)] py-10 overflow-hidden relative">
      <div className="absolute left-0 top-0 z-10 w-32 h-full bg-gradient-to-r from-[var(--bg-surface)] to-transparent pointer-events-none" />
      <div className="absolute right-0 top-0 z-10 w-32 h-full bg-gradient-to-l from-[var(--bg-surface)] to-transparent pointer-events-none" />
      
      <p className="text-center font-mono text-xs tracking-[0.2em] text-[var(--text-muted)] mb-8">
        TRUSTED BY TEAMS AT
      </p>

      <div className="flex w-fit">
        <motion.div 
          className="flex items-center gap-16 px-8"
          animate={{ x: "-50%" }}
          transition={{ duration: 30, ease: "linear", repeat: Infinity }}
        >
          {/* Double the list for seamless loop */}
          {[...logos, ...logos].map((logo, idx) => (
            <div key={idx} className="font-syne text-2xl font-bold text-white/30 hover:text-white/70 transition-colors whitespace-nowrap cursor-default">
              {logo}
            </div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}
