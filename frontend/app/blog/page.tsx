import { client } from "@/lib/sanity";
import Link from "next/link";
import { HoverCard } from "@/components/ui/hover-card";

export const revalidate = 60; // ISR

export default async function BlogIndex() {
  const query = `*[_type == "post"] | order(publishedAt desc) {
    _id, title, slug, publishedAt, category, author
  }`;
  
  let posts = [];
  try {
    posts = await client.fetch(query);
  } catch (e) {
    // Graceful fallback for demo when Sanity project isn't connected
    posts = [
      { _id: "1", title: "Automating Contextual PR Reviews with tree-sitter", slug: { current: "context-reviews" }, publishedAt: "2026-03-21T00:00:00Z", category: "Engineering", author: "Sarah Jenkins" },
      { _id: "2", title: "How We Built a Hybrid RAG Engine on Qdrant", slug: { current: "rag-engine" }, publishedAt: "2026-02-15T00:00:00Z", category: "Architecture", author: "David Chen" },
      { _id: "3", title: "Securing Python Pipelines with Bandit via Celery", slug: { current: "backend-security" }, publishedAt: "2026-01-10T00:00:00Z", category: "Security", author: "Lena Vogue" }
    ];
  }

  return (
    <div className="min-h-[100svh] pt-40 pb-20 px-6 max-w-7xl mx-auto relative z-10">
      <div className="mb-16">
        <h1 className="font-syne text-5xl font-extrabold text-[var(--text-primary)] mb-6">The Draftly <span className="text-[var(--accent-secondary)]">Blog</span></h1>
        <p className="font-dm-sans text-xl text-[var(--text-secondary)] font-light">Insights, changelogs, and engineering deep-dives.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
        {posts.map((post: any) => (
          <Link key={post._id} href={`/blog/${post.slug.current}`} data-cursor="pointer">
            <HoverCard className="h-full w-full">
              <div className="flex flex-col h-full min-h-[220px]">
                <span className="text-[var(--accent-secondary)] font-mono text-xs mb-4 uppercase tracking-widest">{post.category}</span>
                <h2 className="font-syne text-2xl font-bold text-[var(--text-primary)] mb-4">{post.title}</h2>
                <div className="mt-auto pt-6 flex items-center justify-between text-[var(--text-muted)] text-sm font-mono">
                  <span>{post.author}</span>
                  <span>{new Date(post.publishedAt).toLocaleDateString()}</span>
                </div>
              </div>
            </HoverCard>
          </Link>
        ))}
      </div>
    </div>
  );
}
