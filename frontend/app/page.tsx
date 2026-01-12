"use client";

import { useEffect } from "react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Navbar } from "@/components/landing/navbar";
import { TestimonialMarquee } from "@/components/landing/testimonial-marquee";
import { FeaturesSection } from "@/components/landing/features-section";
import { ArrowRight, Check } from "lucide-react";

export default function LandingPage() {
  useEffect(() => {
    // Initialize UnicornStudio
    if (typeof window !== "undefined" && !window.UnicornStudio) {
      window.UnicornStudio = {
        isInitialized: false,
        init: () => {} // Placeholder, will be replaced by the script
      };
      const script = document.createElement("script");
      script.src =
        "https://cdn.jsdelivr.net/gh/hiunicornstudio/unicornstudio.js@v2.0.1/dist/unicornStudio.umd.js";
      script.onload = () => {
        if (window.UnicornStudio && !window.UnicornStudio.isInitialized) {
          window.UnicornStudio.init();
          window.UnicornStudio.isInitialized = true;
        }
      };
      (document.head || document.body).appendChild(script);
    }
  }, []);

  return (
    <div className="min-h-screen bg-background">
      <Navbar />

      {/* Hero Section */}
      <section className="relative h-screen flex items-end overflow-hidden">
        {/* UnicornStudio Background */}
        <div
          className="absolute inset-0 -z-10"
          data-us-project="YPlMEyPmhY6DktQEJMyB"
          style={{ width: "100%", height: "100%" }}
        />

        {/* Gradient Overlay for better text readability */}
        <div className="absolute inset-0 bg-gradient-to-t from-background via-background/50 to-transparent -z-10" />

        {/* Hero Content */}
        <div className="max-w-7xl mx-auto px-6 lg:px-8 pb-24 md:pb-32">
          <div className="max-w-3xl">
            <h1 className="text-6xl md:text-7xl lg:text-8xl font-bold tracking-tighter mb-6 leading-none">
              INTELLIGENT
              <br />
              ANALYTICS,
              <br />
              <span className="text-accent">FINALLY.</span>
            </h1>
            <p className="text-xl md:text-2xl text-muted-foreground mb-8 max-w-xl font-light">
              AI-powered document search that transforms how you explore and analyze
              your documents with precision.
            </p>
            <div className="flex flex-col sm:flex-row gap-4">
              <Button size="lg" className="text-base" asChild>
                <Link href="/app">
                  Try it out
                  <ArrowRight className="ml-2 w-5 h-5" />
                </Link>
              </Button>
              <Button size="lg" variant="outline" className="text-base" asChild>
                <Link href="#features">Learn more</Link>
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Testimonials Marquee */}
      <section className="bg-muted/30">
        <TestimonialMarquee />
      </section>

      {/* Features Section */}
      <FeaturesSection />

      {/* Solutions Section */}
      <section id="solutions" className="py-24 px-6 lg:px-8 bg-muted/30">
        <div className="max-w-7xl mx-auto">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="text-sm font-bold uppercase tracking-widest text-muted-foreground mb-3">
                Solutions
              </h2>
              <h3 className="text-4xl md:text-5xl font-bold mb-6">
                Built for Document-Heavy Workflows
              </h3>
              <p className="text-lg text-muted-foreground mb-8">
                exact-search understands complex document relationships. Scan folders,
                follow cross-references, and extract precise answers from PDFs, DOCX,
                and other formats.
              </p>
              <ul className="space-y-4">
                {[
                  "Cohort analysis & retention tracking",
                  "Revenue analytics & forecasting",
                  "Customer journey mapping",
                  "A/B test analysis & optimization",
                  "Funnel conversion tracking",
                ].map((item, i) => (
                  <li key={i} className="flex items-center gap-3">
                    <div className="w-6 h-6 rounded-full bg-accent flex items-center justify-center flex-shrink-0">
                      <Check className="w-4 h-4 text-background" />
                    </div>
                    <span className="text-foreground">{item}</span>
                  </li>
                ))}
              </ul>
            </div>
            <div className="relative">
              <div className="aspect-square bg-gradient-to-br from-accent/20 to-accent/5 rounded-lg border-2 border-border flex items-center justify-center">
                <div className="text-center p-8">
                  <div className="text-6xl font-bold mb-4">40%</div>
                  <div className="text-muted-foreground">
                    Average increase in conversion rates
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 px-6 lg:px-8">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl md:text-5xl font-bold mb-6">
            Ready to Transform Your Document Search?
          </h2>
          <p className="text-xl text-muted-foreground mb-8">
            Join teams using exact-search to find answers faster with AI-powered precision.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button size="lg" className="text-base" asChild>
              <Link href="/app">Start Free Trial</Link>
            </Button>
            <Button size="lg" variant="outline" className="text-base" asChild>
              <Link href="/pricing">View Pricing</Link>
            </Button>
          </div>
          <p className="text-sm text-muted-foreground mt-6">
            No credit card required · 14-day free trial · Cancel anytime
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border bg-muted/30">
        <div className="max-w-7xl mx-auto px-6 lg:px-8 py-12">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 mb-8">
            <div>
              <h4 className="font-bold mb-4 text-sm uppercase tracking-wider">
                Product
              </h4>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li>
                  <Link href="#features" className="hover:text-foreground">
                    Features
                  </Link>
                </li>
                <li>
                  <Link href="/pricing" className="hover:text-foreground">
                    Pricing
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:text-foreground">
                    Integrations
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:text-foreground">
                    API
                  </Link>
                </li>
              </ul>
            </div>
            <div>
              <h4 className="font-bold mb-4 text-sm uppercase tracking-wider">
                Company
              </h4>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li>
                  <Link href="#about" className="hover:text-foreground">
                    About
                  </Link>
                </li>
                <li>
                  <Link href="#blog" className="hover:text-foreground">
                    Blog
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:text-foreground">
                    Careers
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:text-foreground">
                    Contact
                  </Link>
                </li>
              </ul>
            </div>
            <div>
              <h4 className="font-bold mb-4 text-sm uppercase tracking-wider">
                Resources
              </h4>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li>
                  <Link href="#" className="hover:text-foreground">
                    Documentation
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:text-foreground">
                    Help Center
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:text-foreground">
                    Community
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:text-foreground">
                    Status
                  </Link>
                </li>
              </ul>
            </div>
            <div>
              <h4 className="font-bold mb-4 text-sm uppercase tracking-wider">
                Legal
              </h4>
              <ul className="space-y-2 text-sm text-muted-foreground">
                <li>
                  <Link href="#" className="hover:text-foreground">
                    Privacy
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:text-foreground">
                    Terms
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:text-foreground">
                    Security
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:text-foreground">
                    GDPR
                  </Link>
                </li>
              </ul>
            </div>
          </div>
          <div className="border-t border-border pt-8 flex flex-col md:flex-row justify-between items-center gap-4">
            <div className="flex items-center gap-2">
              <div className="w-6 h-6 bg-accent flex items-center justify-center text-background font-bold text-sm">
                E
              </div>
              <span className="font-bold">exact-search</span>
            </div>
            <p className="text-sm text-muted-foreground">
              © 2026 exact-search by Vedant. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

// TypeScript declaration for UnicornStudio
declare global {
  interface Window {
    UnicornStudio: {
      isInitialized: boolean;
      init: () => void;
    };
  }
}
