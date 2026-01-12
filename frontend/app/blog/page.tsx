"use client";

import Link from "next/link";
import { Navbar } from "@/components/landing/navbar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Calendar, Clock, ArrowRight } from "lucide-react";

const blogPosts = [
  {
    id: 1,
    title: "Introducing exact-search: AI-Powered Document Analytics",
    excerpt:
      "Learn how exact-search uses agentic AI to transform document search and analysis, making it faster and more accurate than traditional methods.",
    author: "Vedant",
    date: "2026-01-12",
    readTime: "5 min read",
    category: "Product",
    featured: true,
  },
  {
    id: 2,
    title: "How Agentic Search Outperforms Traditional RAG Systems",
    excerpt:
      "Discover why our three-phase exploration strategy (scan, deep dive, backtrack) delivers better results than pre-computed embeddings.",
    author: "Vedant",
    date: "2026-01-10",
    readTime: "8 min read",
    category: "Technology",
    featured: false,
  },
  {
    id: 3,
    title: "Optimizing Document Parsing with Docling",
    excerpt:
      "A deep dive into how we achieved 5-15x faster document processing through smart caching, GPU acceleration, and format-specific optimizations.",
    author: "Vedant",
    date: "2026-01-08",
    readTime: "6 min read",
    category: "Engineering",
    featured: false,
  },
  {
    id: 4,
    title: "Building a Modern SaaS Landing Page with Next.js and shadcn/ui",
    excerpt:
      "Behind the scenes look at how we built our high-converting landing page using Next.js, Tailwind CSS, and shadcn components.",
    author: "Vedant",
    date: "2026-01-05",
    readTime: "7 min read",
    category: "Design",
    featured: false,
  },
  {
    id: 5,
    title: "Real-Time Analytics: WebSocket Architecture Explained",
    excerpt:
      "Learn how we implemented real-time document processing with WebSocket streaming for instant feedback and live updates.",
    author: "Vedant",
    date: "2026-01-03",
    readTime: "10 min read",
    category: "Engineering",
    featured: false,
  },
  {
    id: 6,
    title: "Privacy-First Analytics: Our Approach to Data Security",
    excerpt:
      "How exact-search ensures GDPR compliance with end-to-end encryption while delivering powerful AI insights.",
    author: "Vedant",
    date: "2026-01-01",
    readTime: "4 min read",
    category: "Security",
    featured: false,
  },
];

export default function BlogPage() {
  const featuredPost = blogPosts.find((post) => post.featured);
  const regularPosts = blogPosts.filter((post) => !post.featured);

  return (
    <div className="min-h-screen bg-background">
      <Navbar />

      <div className="pt-32 pb-24 px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="text-center mb-16">
            <h1 className="text-sm font-bold uppercase tracking-widest text-muted-foreground mb-3">
              Blog
            </h1>
            <h2 className="text-4xl md:text-5xl font-bold mb-4">
              Latest Updates & Insights
            </h2>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              Thoughts on AI, analytics, and building better document search systems.
            </p>
          </div>

          {/* Featured Post */}
          {featuredPost && (
            <Card className="mb-12 border-2 border-accent/50 bg-accent/5">
              <CardHeader>
                <div className="flex items-center gap-2 mb-3">
                  <Badge className="bg-accent text-background">Featured</Badge>
                  <Badge variant="outline">{featuredPost.category}</Badge>
                </div>
                <CardTitle className="text-3xl mb-4">
                  {featuredPost.title}
                </CardTitle>
                <div className="flex items-center gap-4 text-sm text-muted-foreground">
                  <div className="flex items-center gap-2">
                    <Calendar className="w-4 h-4" />
                    {new Date(featuredPost.date).toLocaleDateString("en-US", {
                      month: "long",
                      day: "numeric",
                      year: "numeric",
                    })}
                  </div>
                  <div className="flex items-center gap-2">
                    <Clock className="w-4 h-4" />
                    {featuredPost.readTime}
                  </div>
                  <div>By {featuredPost.author}</div>
                </div>
              </CardHeader>
              <CardContent>
                <p className="text-muted-foreground mb-6 text-lg leading-relaxed">
                  {featuredPost.excerpt}
                </p>
                <Link
                  href={`#`}
                  className="inline-flex items-center gap-2 text-accent font-bold hover:underline"
                >
                  Read More <ArrowRight className="w-4 h-4" />
                </Link>
              </CardContent>
            </Card>
          )}

          {/* Blog Posts Grid */}
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {regularPosts.map((post) => (
              <Card
                key={post.id}
                className="hover:border-accent/50 transition-all duration-300 hover:shadow-lg"
              >
                <CardHeader>
                  <Badge variant="outline" className="w-fit mb-3">
                    {post.category}
                  </Badge>
                  <CardTitle className="text-xl mb-3">{post.title}</CardTitle>
                  <div className="flex items-center gap-4 text-xs text-muted-foreground">
                    <div className="flex items-center gap-1">
                      <Calendar className="w-3 h-3" />
                      {new Date(post.date).toLocaleDateString("en-US", {
                        month: "short",
                        day: "numeric",
                      })}
                    </div>
                    <div className="flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      {post.readTime}
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground mb-4 leading-relaxed">
                    {post.excerpt}
                  </p>
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-muted-foreground">
                      By {post.author}
                    </span>
                    <Link
                      href={`#`}
                      className="text-sm text-accent font-bold hover:underline inline-flex items-center gap-1"
                    >
                      Read <ArrowRight className="w-3 h-3" />
                    </Link>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="border-t border-border bg-muted/30">
        <div className="max-w-7xl mx-auto px-6 lg:px-8 py-8 text-center">
          <p className="text-sm text-muted-foreground">
            © 2026 exact-search by Vedant. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
  );
}
