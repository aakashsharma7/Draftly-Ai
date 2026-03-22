"use client";
import React, { useState } from "react";
import { motion } from "framer-motion";

export const HoverCard = ({ children, className }: { children: React.ReactNode, className?: string }) => {
  const [hovered, setHovered] = useState(false);
  return (
    <motion.div
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      whileHover={{ y: -4 }}
      className={`relative group rounded-2xl p-[1.5px] overflow-visible transition-all duration-300 ${className}`}
    >
      <div className="absolute inset-0 rounded-2xl bg-[var(--border-subtle)] group-hover:bg-gradient-to-br group-hover:from-[var(--accent-primary)] group-hover:to-[var(--accent-secondary)] transition-colors duration-500 z-0" />
      <div className="relative h-full w-full rounded-[15px] bg-[var(--bg-surface)] p-8 z-10 flex flex-col">
        {children}
      </div>
      {/* Background soft glow */}
      <div className={`absolute -inset-2 z-[-1] rounded-3xl opacity-0 group-hover:opacity-30 bg-gradient-to-br from-[var(--accent-primary)] to-[var(--accent-secondary)] blur-xl transition-opacity duration-500 pointer-events-none`} />
    </motion.div>
  );
};
