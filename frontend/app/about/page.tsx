"use client";

import Link from "next/link";
import { Navbar } from "@/components/landing/navbar";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Github, Linkedin, Mail, ExternalLink } from "lucide-react";

export default function AboutPage() {
  return (
    <div className="min-h-screen bg-background">
      <Navbar />

      <div className="pt-32 pb-24 px-6 lg:px-8">
        <div className="max-w-4xl mx-auto">
          {/* Header */}
          <div className="text-center mb-16">
            <h1 className="text-sm font-bold uppercase tracking-widest text-muted-foreground mb-3">
              About
            </h1>
            <h2 className="text-4xl md:text-5xl font-bold mb-4">
              Built with Purpose
            </h2>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              exact-search is an AI-powered document analytics platform that
              transforms how you explore and understand your documents.
            </p>
          </div>

          {/* Mission */}
          <Card className="mb-12 bg-accent/5 border-2 border-accent/20">
            <CardContent className="p-8">
              <h3 className="text-2xl font-bold mb-4">Our Mission</h3>
              <p className="text-muted-foreground leading-relaxed mb-4">
                Traditional document search systems rely on pre-computed embeddings
                that lose context and miss logical connections. exact-search takes a
                different approach.
              </p>
              <p className="text-muted-foreground leading-relaxed">
                Using agentic AI with a three-phase exploration strategy (parallel
                scan, deep dive, and backtrack), we enable intelligent document
                navigation that works like a human analyst—scanning, reasoning, and
                following cross-references to find precise answers.
              </p>
            </CardContent>
          </Card>

          {/* Technology */}
          <div className="mb-12">
            <h3 className="text-2xl font-bold mb-6">Technology Stack</h3>
            <div className="grid md:grid-cols-2 gap-6">
              <Card>
                <CardContent className="p-6">
                  <h4 className="font-bold mb-3 text-accent">AI & Backend</h4>
                  <ul className="space-y-2 text-sm text-muted-foreground">
                    <li>• Google Gemini 3 Flash (AI reasoning)</li>
                    <li>• Docling (document parsing)</li>
                    <li>• FastAPI (Python backend)</li>
                    <li>• LlamaIndex Workflows (orchestration)</li>
                    <li>• WebSocket (real-time streaming)</li>
                  </ul>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="p-6">
                  <h4 className="font-bold mb-3 text-accent">Frontend & UI</h4>
                  <ul className="space-y-2 text-sm text-muted-foreground">
                    <li>• Next.js 16 (React framework)</li>
                    <li>• TypeScript (type safety)</li>
                    <li>• Tailwind CSS (styling)</li>
                    <li>• shadcn/ui (components)</li>
                    <li>• UnicornStudio (animations)</li>
                  </ul>
                </CardContent>
              </Card>
            </div>
          </div>

          {/* Features */}
          <div className="mb-12">
            <h3 className="text-2xl font-bold mb-6">Key Features</h3>
            <div className="grid md:grid-cols-3 gap-4">
              {[
                "AI-Powered Search",
                "Real-Time Analytics",
                "Multi-Format Support",
                "Smart Caching",
                "GPU Acceleration",
                "Privacy First",
              ].map((feature, i) => (
                <Card key={i} className="bg-muted/30">
                  <CardContent className="p-4 text-center">
                    <div className="font-bold text-sm">{feature}</div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Creator */}
          <Card className="border-2 border-accent/50">
            <CardContent className="p-8">
              <div className="flex flex-col md:flex-row gap-6 items-center">
                <div className="w-24 h-24 rounded-full bg-accent flex items-center justify-center text-background text-3xl font-bold flex-shrink-0">
                  V
                </div>
                <div className="flex-1 text-center md:text-left">
                  <h3 className="text-2xl font-bold mb-2">Created by Vedant</h3>
                  <p className="text-muted-foreground mb-4">
                    Full-stack developer passionate about AI, analytics, and building
                    products that solve real problems. exact-search combines modern
                    web technologies with cutting-edge AI to deliver intelligent
                    document analysis.
                  </p>
                  <div className="flex gap-3 justify-center md:justify-start">
                    <Button variant="outline" size="sm" asChild>
                      <a href="#" target="_blank" rel="noopener noreferrer">
                        <Github className="w-4 h-4 mr-2" />
                        GitHub
                      </a>
                    </Button>
                    <Button variant="outline" size="sm" asChild>
                      <a href="#" target="_blank" rel="noopener noreferrer">
                        <Linkedin className="w-4 h-4 mr-2" />
                        LinkedIn
                      </a>
                    </Button>
                    <Button variant="outline" size="sm" asChild>
                      <a href="mailto:contact@exact-search.com">
                        <Mail className="w-4 h-4 mr-2" />
                        Email
                      </a>
                    </Button>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Open Source */}
          <div className="mt-12 text-center">
            <h3 className="text-2xl font-bold mb-4">Open Source</h3>
            <p className="text-muted-foreground mb-6">
              Based on{" "}
              <a
                href="https://github.com/run-llama/fs-explorer"
                target="_blank"
                rel="noopener noreferrer"
                className="text-accent hover:underline inline-flex items-center gap-1"
              >
                run-llama/fs-explorer
                <ExternalLink className="w-3 h-3" />
              </a>
              , enhanced and transformed into a full SaaS platform.
            </p>
            <Button size="lg" asChild>
              <Link href="/app">Try exact-search Now</Link>
            </Button>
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
