"use client";
import { motion } from "framer-motion";

const stats = [
  { label: "PRs Automatically Reviewed", value: 2.5, suffix: "M+" },
  { label: "Vector Nodes Embedded", value: 50, suffix: "M+" },
  { label: "Security Lints Resolved", value: 100, suffix: "k+" },
  { label: "Multimodal File Types", value: 4, suffix: "" }
];

export default function Stats() {
  return (
    <section className="border-y border-[var(--border-subtle)] bg-[var(--bg-surface)]">
      <div className="mx-auto grid max-w-7xl grid-cols-2 lg:grid-cols-4 divide-x divide-y lg:divide-y-0 divide-[var(--border-subtle)]">
        {stats.map((stat, idx) => (
          <div key={idx} className="flex flex-col items-center justify-center py-16 px-8 text-center">
            <motion.h3 
              initial={{ scale: 0.8, opacity: 0 }}
              whileInView={{ scale: 1, opacity: 1 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: idx * 0.1 }}
              className="font-syne text-5xl md:text-6xl font-extrabold bg-gradient-to-br from-[var(--accent-primary)] to-[var(--accent-secondary)] bg-clip-text text-transparent"
            >
              {stat.value}{stat.suffix}
            </motion.h3>
            <p className="mt-4 font-dm-sans text-xs sm:text-sm font-medium tracking-widest text-[var(--text-secondary)] uppercase">
              {stat.label}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}
