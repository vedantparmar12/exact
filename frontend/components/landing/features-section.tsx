"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  BarChart3,
  Brain,
  Zap,
  Shield,
  Users,
  TrendingUp,
} from "lucide-react";

const features = [
  {
    icon: Brain,
    title: "AI-Powered Insights",
    description:
      "Our advanced AI analyzes your data patterns and surfaces actionable insights automatically, saving hours of manual analysis.",
  },
  {
    icon: BarChart3,
    title: "Real-Time Analytics",
    description:
      "Monitor your metrics as they happen with live dashboards that update in real-time. Never miss a critical business moment.",
  },
  {
    icon: Zap,
    title: "Lightning Fast",
    description:
      "Built for speed. Query millions of events in milliseconds. Experience analytics without the wait.",
  },
  {
    icon: Shield,
    title: "Privacy First",
    description:
      "GDPR compliant with end-to-end encryption. Your data stays secure and private, always.",
  },
  {
    icon: Users,
    title: "Team Collaboration",
    description:
      "Share dashboards, set up alerts, and collaborate seamlessly. Everyone stays on the same page.",
  },
  {
    icon: TrendingUp,
    title: "Predictive Analytics",
    description:
      "Forecast trends, predict churn, and anticipate customer behavior with machine learning models.",
  },
];

export function FeaturesSection() {
  return (
    <section id="features" className="py-24 px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-16">
          <h2 className="text-sm font-bold uppercase tracking-widest text-muted-foreground mb-3">
            Features
          </h2>
          <h3 className="text-4xl md:text-5xl font-bold mb-4">
            Everything You Need
          </h3>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            Powerful analytics tools designed for modern SaaS companies. No technical
            degree required.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <Card
                key={index}
                className="group hover:border-accent/50 transition-all duration-300 hover:shadow-lg bg-card/50 backdrop-blur"
              >
                <CardHeader>
                  <div className="w-12 h-12 bg-accent/10 rounded flex items-center justify-center mb-4 group-hover:bg-accent/20 transition-colors">
                    <Icon className="w-6 h-6 text-accent" />
                  </div>
                  <CardTitle className="text-lg">{feature.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground leading-relaxed">
                    {feature.description}
                  </p>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </div>
    </section>
  );
}
