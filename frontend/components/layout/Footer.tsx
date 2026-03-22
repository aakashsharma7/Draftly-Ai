import Link from "next/link";
import { Github, Twitter, Linkedin } from "lucide-react";

export default function Footer() {
  return (
    <footer className="relative z-10 border-t border-[var(--border-subtle)] bg-[var(--bg-base)] pt-20 pb-8">
      <div className="mx-auto max-w-7xl px-6 md:px-12">
        <div className="grid grid-cols-1 gap-12 md:grid-cols-4 lg:gap-8">
          <div className="md:col-span-1">
            <Link href="/" className="font-syne text-2xl font-bold tracking-tight" data-cursor="pointer">
              <span className="bg-gradient-to-br from-[var(--accent-primary)] to-[var(--accent-secondary)] bg-clip-text text-transparent">
                Draftly.ai
              </span>
            </Link>
            <p className="mt-4 font-dm-sans text-sm text-[var(--text-muted)]">
              The premium AI SaaS platform for next-generation intelligence.
            </p>
            <div className="mt-6 flex gap-4">
              <a href="#" className="text-[var(--text-muted)] transition-all hover:text-[var(--accent-primary)] hover:scale-110" data-cursor="pointer"><Twitter size={20} /></a>
              <a href="#" className="text-[var(--text-muted)] transition-all hover:text-[var(--accent-primary)] hover:scale-110" data-cursor="pointer"><Github size={20} /></a>
              <a href="#" className="text-[var(--text-muted)] transition-all hover:text-[var(--accent-primary)] hover:scale-110" data-cursor="pointer"><Linkedin size={20} /></a>
            </div>
          </div>

          <div>
            <h4 className="font-syne text-sm font-semibold text-[var(--text-primary)]">Product</h4>
            <ul className="mt-4 flex flex-col gap-3 font-dm-sans text-sm text-[var(--text-secondary)]">
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">Features</Link></li>
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">Pricing</Link></li>
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">Integrations</Link></li>
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">Changelog</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="font-syne text-sm font-semibold text-[var(--text-primary)]">Company</h4>
            <ul className="mt-4 flex flex-col gap-3 font-dm-sans text-sm text-[var(--text-secondary)]">
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">About Us</Link></li>
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">Careers</Link></li>
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">Blog</Link></li>
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">Contact</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="font-syne text-sm font-semibold text-[var(--text-primary)]">Legal</h4>
            <ul className="mt-4 flex flex-col gap-3 font-dm-sans text-sm text-[var(--text-secondary)]">
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">Privacy Policy</Link></li>
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">Terms of Service</Link></li>
              <li><Link href="#" className="hover:text-[var(--accent-primary)]" data-cursor="pointer">Cookie Policy</Link></li>
            </ul>
          </div>
        </div>

        <div className="mt-16 flex items-center justify-between border-t border-[var(--border-subtle)] pt-8 font-mono text-xs text-[var(--text-muted)]">
          <p>© {new Date().getFullYear()} Draftly.ai Inc. All rights reserved.</p>
          <div className="flex gap-4">
            <span>Status: All systems operational</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
