"use client";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";

export default function Hero() {
  const headline = "Automated Code Review & Multimodal RAG";
  const words = headline.split(" ");

  return (
    <section className="relative flex min-h-[100svh] flex-col items-center justify-center overflow-hidden pt-32 pb-20">
      {/* Badge */}
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5 }}
        className="mb-8 flex items-center rounded-full border border-[var(--border-subtle)] bg-[rgba(255,255,255,0.03)] px-4 py-1.5 backdrop-blur-md"
      >
        <div className="mr-2 h-2 w-2 rounded-full bg-[var(--accent-secondary)]" 
             style={{ animation: "pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite" }} />
        <span className="font-mono text-xs text-[var(--text-secondary)]">
          v2.0: Now with Whisper Audio Ingestion
        </span>
      </motion.div>

      {/* Headline */}
      <h1 className="max-w-5xl text-center font-syne text-[clamp(44px,7vw,80px)] font-extrabold leading-[1.1] tracking-tight text-[var(--text-primary)]">
        {words.map((word, i) => {
          const isHighlight = word === "Review" || word === "Multimodal" || word === "RAG";
          return (
            <motion.span
              key={i}
              initial={{ opacity: 0, y: 40 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: i * 0.05, ease: [0.22, 1, 0.36, 1] }}
              className={`inline-block mr-3 tracking-tighter ${isHighlight ? "bg-gradient-to-br from-[var(--accent-primary)] to-[var(--accent-secondary)] bg-clip-text text-transparent" : ""}`}
            >
              {word}
            </motion.span>
          );
        })}
      </h1>

      {/* Sub-headline */}
      <motion.p
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4, delay: 0.5 }}
        className="mt-8 max-w-2xl text-center font-dm-sans text-lg text-[var(--text-secondary)] md:text-xl font-light leading-relaxed"
      >
        Draftly.ai unifies LangChain GPT-4o inline PR comments, tree-sitter AST parsing, and a Qdrant-backed hybrid vector database for your entire technical wiki. 
      </motion.p>

      {/* CTA Group */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4, delay: 0.7 }}
        className="mt-10 flex flex-col gap-4 sm:flex-row"
      >
        <motion.div whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.97 }}>
          <Button 
            className="h-auto rounded-xl bg-gradient-to-r from-[var(--accent-primary)] to-[var(--accent-secondary)] px-8 py-4 font-syne text-base font-medium text-white shadow-[var(--border-glow)] transition-shadow hover:shadow-[var(--glow-violet)] border-none"
            data-cursor="pointer"
          >
            Connect GitHub
          </Button>
        </motion.div>
        
        <motion.div whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.97 }}>
          <Button 
            variant="outline"
            className="h-auto rounded-xl border-[var(--border-glow)] bg-transparent px-8 py-4 font-syne text-base font-medium text-[var(--text-primary)] hover:bg-[var(--bg-surface)] hover:text-white"
            data-cursor="pointer"
          >
            View Documentation
          </Button>
        </motion.div>
      </motion.div>

      {/* Hero Visual Mockup */}
      <motion.div
        initial={{ opacity: 0, y: 80 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, delay: 0.9, ease: [0.22, 1, 0.36, 1] }}
        className="relative mt-24 w-full max-w-5xl px-6"
        style={{ perspective: "1200px" }}
      >
        <motion.div 
          className="relative aspect-[16/9] w-full rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-2 shadow-2xl overflow-hidden"
          style={{ transform: "rotateX(6deg)", transformStyle: "preserve-3d" }}
        >
          {/* Mockup Top Bar */}
          <div className="mb-4 flex items-center gap-2 px-3 pt-2">
            <div className="h-3 w-3 rounded-full bg-red-500/30 border border-red-500/50" />
            <div className="h-3 w-3 rounded-full bg-yellow-500/30 border border-yellow-500/50" />
            <div className="h-3 w-3 rounded-full bg-green-500/30 border border-green-500/50" />
          </div>
          {/* Mockup Inner Content */}
          <div className="h-full w-full rounded-xl border border-[var(--border-subtle)] bg-[#0A0A0F] absolute inset-x-0 bottom-0 top-12 overflow-hidden mx-2 max-w-[calc(100%-16px)]">
            <div className="absolute inset-0 bg-gradient-to-br from-[var(--accent-primary)]/10 to-transparent pointer-events-none" />
            {/* Fake PR Review UI */}
            <div className="flex flex-col h-full p-6 text-left">
              <div className="flex items-center gap-3 mb-6">
                <div className="h-10 w-10 rounded-full bg-rose-500/20 border border-rose-500/40 flex items-center justify-center text-rose-400 font-mono text-sm">PR</div>
                <div>
                  <div className="h-4 w-48 rounded bg-[rgba(255,255,255,0.1)] mb-2" />
                  <div className="h-3 w-32 rounded bg-[rgba(255,255,255,0.05)]" />
                </div>
              </div>
              <div className="bg-[rgba(255,255,255,0.03)] border border-[rgba(255,255,255,0.08)] rounded-xl p-4 font-mono text-sm text-[var(--text-secondary)]">
                <span className="text-red-400">- password = "hardcoded_secret"</span><br/>
                <span className="text-green-400">+ password = os.getenv("DB_PASSWORD")</span>
              </div>
              <div className="mt-4 bg-[var(--accent-primary)]/10 border border-[var(--accent-primary)]/30 rounded-xl p-4 self-end max-w-md">
                 <p className="font-dm-sans text-sm text-[var(--text-primary)]">
                   <strong className="text-[var(--accent-secondary)]">Draftly Bot:</strong> Removed hardcoded credentials. Bandit security scan passed successfully. AST tree verified.
                 </p>
              </div>
            </div>
          </div>
        </motion.div>

        {/* Floating Badges */}
        <div className="absolute -left-6 top-32 rounded-xl border border-[var(--border-glow)] bg-[var(--bg-surface)]/80 px-4 py-3 backdrop-blur-md shadow-lg" style={{ transform: 'translateZ(60px)' }}>
          <span className="font-mono text-xs text-[var(--accent-secondary)]">tree-sitter AST</span>
        </div>
        <div className="absolute -right-2 top-16 rounded-xl border border-[var(--border-glow)] bg-[var(--bg-surface)]/80 px-4 py-3 backdrop-blur-md shadow-lg" style={{ transform: 'translateZ(90px)' }}>
          <span className="font-mono text-xs text-[var(--text-primary)]">Bandit Security</span>
        </div>
      </motion.div>

      <style jsx global>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; transform: scale(1); }
          50% { opacity: 0.5; transform: scale(1.5); }
        }
      `}</style>
    </section>
  );
}
