"use client";

import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Navbar } from "@/components/landing/navbar";
import { Check } from "lucide-react";

const plans = [
  {
    name: "Starter",
    price: "29",
    description: "Perfect for small teams getting started",
    features: [
      "Up to 100,000 events/month",
      "3 team members",
      "Basic dashboards",
      "7-day data retention",
      "Email support",
      "API access",
    ],
    cta: "Start Free Trial",
    popular: false,
  },
  {
    name: "Professional",
    price: "99",
    description: "For growing companies with advanced needs",
    features: [
      "Up to 1M events/month",
      "Unlimited team members",
      "Custom dashboards",
      "1-year data retention",
      "Priority support",
      "Advanced API access",
      "AI-powered insights",
      "Custom reports",
    ],
    cta: "Start Free Trial",
    popular: true,
  },
  {
    name: "Enterprise",
    price: "Custom",
    description: "For large organizations with custom requirements",
    features: [
      "Unlimited events",
      "Unlimited team members",
      "White-label dashboards",
      "Unlimited data retention",
      "24/7 dedicated support",
      "Custom integrations",
      "Advanced AI models",
      "SLA guarantees",
      "On-premise deployment",
    ],
    cta: "Contact Sales",
    popular: false,
  },
];

export default function PricingPage() {
  return (
    <div className="min-h-screen bg-background">
      <Navbar />

      <div className="pt-32 pb-24 px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="text-center mb-16">
            <h1 className="text-sm font-bold uppercase tracking-widest text-muted-foreground mb-3">
              Pricing
            </h1>
            <h2 className="text-4xl md:text-5xl font-bold mb-4">
              Simple, Transparent Pricing
            </h2>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              Choose the plan that's right for you. All plans include a 14-day free
              trial.
            </p>
          </div>

          {/* Pricing Cards */}
          <div className="grid md:grid-cols-3 gap-8 mb-16">
            {plans.map((plan, index) => (
              <Card
                key={index}
                className={`relative ${
                  plan.popular
                    ? "border-accent shadow-lg scale-105"
                    : "border-border"
                }`}
              >
                {plan.popular && (
                  <div className="absolute -top-4 left-1/2 -translate-x-1/2">
                    <Badge className="bg-accent text-background">Most Popular</Badge>
                  </div>
                )}
                <CardHeader>
                  <CardTitle className="text-2xl mb-2">{plan.name}</CardTitle>
                  <p className="text-sm text-muted-foreground">{plan.description}</p>
                  <div className="mt-6">
                    {plan.price === "Custom" ? (
                      <div className="text-4xl font-bold">Custom</div>
                    ) : (
                      <div>
                        <span className="text-4xl font-bold">${plan.price}</span>
                        <span className="text-muted-foreground">/month</span>
                      </div>
                    )}
                  </div>
                </CardHeader>
                <CardContent>
                  <Button
                    className="w-full mb-6"
                    variant={plan.popular ? "default" : "outline"}
                    asChild
                  >
                    <Link href={plan.price === "Custom" ? "#" : "/signup"}>
                      {plan.cta}
                    </Link>
                  </Button>
                  <ul className="space-y-3">
                    {plan.features.map((feature, i) => (
                      <li key={i} className="flex items-start gap-3">
                        <Check className="w-5 h-5 text-accent flex-shrink-0 mt-0.5" />
                        <span className="text-sm">{feature}</span>
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* FAQ Section */}
          <div className="max-w-3xl mx-auto">
            <h3 className="text-2xl font-bold text-center mb-8">
              Frequently Asked Questions
            </h3>
            <div className="space-y-6">
              <div>
                <h4 className="font-bold mb-2">Can I change plans later?</h4>
                <p className="text-muted-foreground text-sm">
                  Yes! You can upgrade or downgrade your plan at any time. Changes
                  take effect immediately, and we'll prorate the difference.
                </p>
              </div>
              <div>
                <h4 className="font-bold mb-2">What payment methods do you accept?</h4>
                <p className="text-muted-foreground text-sm">
                  We accept all major credit cards (Visa, MasterCard, American
                  Express) and offer annual billing with a 20% discount.
                </p>
              </div>
              <div>
                <h4 className="font-bold mb-2">Is there a free trial?</h4>
                <p className="text-muted-foreground text-sm">
                  Yes! All plans include a 14-day free trial. No credit card required
                  to get started.
                </p>
              </div>
              <div>
                <h4 className="font-bold mb-2">What happens after my trial ends?</h4>
                <p className="text-muted-foreground text-sm">
                  You'll be notified before your trial ends. You can choose to
                  subscribe or your account will be paused (data retained for 30
                  days).
                </p>
              </div>
            </div>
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
