"use client";

import { useEffect, useState } from "react";
import { motion, useScroll, useMotionValueEvent } from "framer-motion";
import Link from "next/link";
import { Button } from "@/components/ui/button";

export default function Navbar() {
  const { scrollY } = useScroll();
  const [isScrolled, setIsScrolled] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useMotionValueEvent(scrollY, "change", (latest) => {
    setIsScrolled(latest > 60);
  });

  if (!mounted) return null;

  return (
    <motion.header
      initial={{ y: -50, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5, delay: 0.1 }}
      className={`fixed top-4 left-1/2 z-50 w-[90%] max-w-5xl -translate-x-1/2 transition-all duration-300 ${isScrolled
          ? "rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-surface)]/60 backdrop-blur-[20px] py-3 shadow-2xl"
          : "bg-transparent py-4"
        }`}
    >
      <div className="flex items-center justify-between px-6">
        <Link href="/" className="font-syne text-xl font-bold tracking-tight" data-cursor="pointer">
          <span className="bg-gradient-to-br from-[var(--accent-primary)] to-[var(--accent-secondary)] bg-clip-text text-transparent">
            Draftly.ai
          </span>
        </Link>

        <nav className="hidden items-center gap-8 md:flex">
          {["Features", "Pricing", "Testimonials", "Blog"].map((item) => (
            <Link
              key={item}
              href={`#${item.toLowerCase()}`}
              className="group relative font-dm-sans text-sm text-[var(--text-secondary)] transition-colors hover:text-[var(--text-primary)]"
              data-cursor="pointer"
            >
              {item}
              <span className="absolute -bottom-1 left-0 h-[1px] w-full origin-left scale-x-0 bg-[var(--accent-primary)] transition-transform duration-300 ease-out group-hover:scale-x-100" />
            </Link>
          ))}
        </nav>

        <div className="flex items-center">
          <Button
            className="group relative overflow-hidden rounded-xl border border-[var(--border-glow)] bg-[var(--bg-base)] px-6 font-syne text-[var(--text-primary)] transition-all hover:border-transparent hover:shadow-[var(--glow-violet)]"
            data-cursor="pointer"
          >
            <span className="relative z-10 transition-colors group-hover:text-white">Get Started</span>
            <div className="absolute inset-0 z-0 bg-gradient-to-r from-[var(--accent-primary)] to-[var(--accent-secondary)] opacity-0 transition-opacity duration-300 group-hover:opacity-100" />
          </Button>
        </div>
      </div>
    </motion.header>
  );
}
