"use client";
import { motion } from "framer-motion";
import { HoverCard } from "@/components/ui/hover-card";
import { Shield, Sparkles, Code2, Database } from "lucide-react";

const features = [
  {
    title: "AI Code Reviews",
    description: "Deep AST parsing using tree-sitter coupled with LangChain GPT-4o for inline, context-aware GitHub PR feedback.",
    icon: <Code2 size={24} className="text-[var(--accent-primary)]" />,
    className: "md:col-span-2",
  },
  {
    title: "Bandit Security Scanning",
    description: "Built-in automated vulnerability detection for Python pipelines executed natively via Celery workers.",
    icon: <Shield size={24} className="text-[var(--accent-primary)]" />,
    className: "md:col-span-1",
  },
  {
    title: "Multimodal RAG Engine",
    description: "Ingest PDFs via PyMuPDF, Images via CLIP ViT-B/32, and Audio via Whisper into a Qdrant hybrid vector store.",
    icon: <Database size={24} className="text-[var(--accent-primary)]" />,
    className: "md:col-span-1",
  },
  {
    title: "SSE Chat Engine",
    description: "Interact with your repository and uploaded wiki documents instantly via LlamaIndex CondensePlusContext streaming chats.",
    icon: <Sparkles size={24} className="text-[var(--accent-primary)]" />,
    className: "md:col-span-2",
  },
];

export default function Features() {
  return (
    <section id="features" className="py-32 relative z-10 px-6 max-w-7xl mx-auto">
      <div className="flex flex-col items-center mb-20 text-center">
        <h2 className="font-syne text-4xl md:text-5xl font-bold text-[var(--text-primary)]">
          Architected for <span className="bg-gradient-to-r from-[var(--accent-primary)] to-[var(--accent-secondary)] bg-clip-text text-transparent">Engineers</span>
        </h2>
        <div className="mt-6 h-[2px] w-24 bg-gradient-to-r from-[var(--accent-primary)] to-[var(--accent-secondary)] rounded-full" />
        <p className="mt-6 max-w-2xl font-dm-sans text-[var(--text-secondary)] text-lg">
          We rebuilt the review and retrieval stack utilizing hybrid search (Dense + BM25) and async queues so your workflows never block.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {features.map((feature, idx) => (
          <motion.div
            key={idx}
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5, delay: idx * 0.1 }}
            className={feature.className}
          >
            <HoverCard className="h-full">
              <div className="mb-6 inline-flex h-12 w-12 items-center justify-center rounded-xl bg-[var(--accent-primary)]/10 border border-[var(--accent-primary)]/20">
                {feature.icon}
              </div>
              <h3 className="font-syne text-xl font-semibold text-[var(--text-primary)] mb-3">
                {feature.title}
              </h3>
              <p className="font-dm-sans text-[15px] leading-relaxed text-[var(--text-secondary)]">
                {feature.description}
              </p>
            </HoverCard>
          </motion.div>
        ))}
      </div>
    </section>
  );
}
