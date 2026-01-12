"use client";

import { Card, CardContent } from "@/components/ui/card";

type Testimonial = {
  name: string;
  company: string;
  quote: string;
  avatar: string;
};

const testimonials: Testimonial[] = [
  {
    name: "Sarah Chen",
    company: "TechCorp Inc.",
    quote: "StatsAI transformed how we understand our customers. The insights are incredible.",
    avatar: "SC",
  },
  {
    name: "Marcus Rodriguez",
    company: "GrowthLabs",
    quote: "Finally, analytics that actually help us make decisions. Game changer for our team.",
    avatar: "MR",
  },
  {
    name: "Emily Watson",
    company: "DataFlow Systems",
    quote: "The AI-powered insights save us hours of manual analysis every single day.",
    avatar: "EW",
  },
  {
    name: "James Kim",
    company: "Velocity Software",
    quote: "ROI within the first month. The predictive analytics are phenomenal.",
    avatar: "JK",
  },
  {
    name: "Laura Martinez",
    company: "CloudScale",
    quote: "Best analytics platform we've used. The interface is beautiful and powerful.",
    avatar: "LM",
  },
  {
    name: "David Park",
    company: "InnovateTech",
    quote: "StatsAI gives us a competitive edge. We can see trends before our competitors.",
    avatar: "DP",
  },
  {
    name: "Rachel Green",
    company: "Startup Studio",
    quote: "Intuitive, powerful, and affordable. Perfect for growing companies like ours.",
    avatar: "RG",
  },
  {
    name: "Michael Foster",
    company: "Enterprise Solutions",
    quote: "The real-time dashboards changed how our executive team makes decisions.",
    avatar: "MF",
  },
  {
    name: "Sophia Anderson",
    company: "Digital Dynamics",
    quote: "Customer support is outstanding. The product delivers on every promise.",
    avatar: "SA",
  },
  {
    name: "Alex Turner",
    company: "FutureStack",
    quote: "We've tried them all. StatsAI is the only one that truly understands SaaS metrics.",
    avatar: "AT",
  },
];

const testimonials2: Testimonial[] = [
  {
    name: "Nina Patel",
    company: "MarketPulse",
    quote: "The conversion tracking is spot-on. We optimized our funnel and grew 40%.",
    avatar: "NP",
  },
  {
    name: "Chris Baker",
    company: "SalesForce Pro",
    quote: "Integration was seamless. Up and running in less than 10 minutes.",
    avatar: "CB",
  },
  {
    name: "Jessica Liu",
    company: "RevOps Team",
    quote: "The cohort analysis features are exactly what we needed for retention tracking.",
    avatar: "JL",
  },
  {
    name: "Ryan Cooper",
    company: "MetricsMatter",
    quote: "Beautiful visualizations that our CEO actually understands. Worth every penny.",
    avatar: "RC",
  },
  {
    name: "Amanda Singh",
    company: "GrowthHackers Co",
    quote: "A/B test analysis has never been easier. Our conversion rates doubled.",
    avatar: "AS",
  },
  {
    name: "Tom Wilson",
    company: "ScaleUp Ventures",
    quote: "The predictive churn model saved us thousands in customer acquisition costs.",
    avatar: "TW",
  },
  {
    name: "Olivia Brown",
    company: "DataFirst",
    quote: "Custom dashboards for every team member. Everyone loves using it daily.",
    avatar: "OB",
  },
  {
    name: "Ethan Davis",
    company: "TechLeaders",
    quote: "Privacy-first analytics without sacrificing insights. Exactly what we wanted.",
    avatar: "ED",
  },
  {
    name: "Maya Johnson",
    company: "InsightHub",
    quote: "The event tracking is incredibly flexible. We track everything that matters.",
    avatar: "MJ",
  },
  {
    name: "Luke Thompson",
    company: "AnalyticsNow",
    quote: "Migrated from Google Analytics. StatsAI is 10x better for SaaS companies.",
    avatar: "LT",
  },
];

function TestimonialCard({ testimonial }: { testimonial: Testimonial }) {
  return (
    <Card className="flex-shrink-0 w-80 mx-3 bg-card/50 backdrop-blur border-border/50">
      <CardContent className="p-6">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-12 h-12 rounded-full bg-accent flex items-center justify-center text-background font-bold">
            {testimonial.avatar}
          </div>
          <div>
            <div className="font-bold text-sm">{testimonial.name}</div>
            <div className="text-xs text-muted-foreground">{testimonial.company}</div>
          </div>
        </div>
        <p className="text-sm text-muted-foreground italic leading-relaxed">
          "{testimonial.quote}"
        </p>
      </CardContent>
    </Card>
  );
}

export function TestimonialMarquee() {
  return (
    <div className="py-20 overflow-hidden">
      <div className="mb-12 text-center">
        <h2 className="text-sm font-bold uppercase tracking-widest text-muted-foreground mb-2">
          Trusted by Teams
        </h2>
        <p className="text-3xl font-bold">What Our Customers Say</p>
      </div>

      {/* First Row - Moving Left */}
      <div className="relative mb-6">
        <div className="flex animate-marquee-left">
          {[...testimonials, ...testimonials].map((testimonial, index) => (
            <TestimonialCard key={`row1-${index}`} testimonial={testimonial} />
          ))}
        </div>
      </div>

      {/* Second Row - Moving Right */}
      <div className="relative">
        <div className="flex animate-marquee-right">
          {[...testimonials2, ...testimonials2].map((testimonial, index) => (
            <TestimonialCard key={`row2-${index}`} testimonial={testimonial} />
          ))}
        </div>
      </div>
    </div>
  );
}
