"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import {
  Brain,
  FileSearch,
  MessageSquare,
  Sparkles,
  Shield,
  Zap,
  ArrowRight,
  Check,
} from "lucide-react";
import { Button } from "@/components/ui/button";

const features = [
  {
    icon: FileSearch,
    title: "Document Intelligence",
    description: "Upload PDFs, DOCX, and more. AI parses, chunks, and indexes everything for instant retrieval.",
  },
  {
    icon: MessageSquare,
    title: "Grounded AI Chat",
    description: "Every answer is backed by your documents with source citations and confidence scores.",
  },
  {
    icon: Sparkles,
    title: "Agentic Workflow",
    description: "Multi-step AI agent that plans, retrieves, reflects, and asks follow-ups when needed.",
  },
  {
    icon: Shield,
    title: "Enterprise Security",
    description: "JWT auth, RBAC, rate limiting, audit logs, and production-grade security out of the box.",
  },
  {
    icon: Zap,
    title: "Lightning Fast",
    description: "Vector search with pgvector, background processing, and optimized RAG pipeline.",
  },
  {
    icon: Brain,
    title: "Research Workspace",
    description: "Projects, collections, bookmarks, saved prompts, and conversation history.",
  },
];

const plans = [
  { name: "Free", price: "$0", features: ["50 AI calls/day", "5GB storage", "Basic RAG", "1 project"] },
  { name: "Pro", price: "$29", features: ["500 AI calls/day", "50GB storage", "Advanced agent", "Unlimited projects", "Priority support"], popular: true },
  { name: "Team", price: "$79", features: ["Unlimited AI calls", "200GB storage", "Team workspace", "Admin dashboard", "API access"] },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background gradient-bg">
      <nav className="fixed top-0 z-50 w-full border-b border-border bg-background/80 backdrop-blur-xl">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-6">
          <div className="flex items-center gap-2">
            <Brain className="h-7 w-7 text-primary" />
            <span className="text-xl font-bold gradient-text">NeuraDesk</span>
          </div>
          <div className="hidden md:flex items-center gap-8 text-sm text-muted">
            <a href="#features" className="hover:text-foreground transition-colors">Features</a>
            <a href="#pricing" className="hover:text-foreground transition-colors">Pricing</a>
          </div>
          <div className="flex items-center gap-3">
            <Link href="/login">
              <Button variant="ghost" size="sm">Sign In</Button>
            </Link>
            <Link href="/register">
              <Button size="sm">Get Started</Button>
            </Link>
          </div>
        </div>
      </nav>

      <section className="pt-32 pb-20 px-6">
        <div className="mx-auto max-w-4xl text-center">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <div className="inline-flex items-center gap-2 rounded-full border border-border bg-card/50 px-4 py-1.5 text-sm text-muted mb-8">
              <Sparkles className="h-4 w-4 text-accent" />
              AI-Powered Research Workspace
            </div>
            <h1 className="text-5xl md:text-7xl font-bold tracking-tight leading-tight">
              Your intelligent{" "}
              <span className="gradient-text">second brain</span>
            </h1>
            <p className="mt-6 text-lg text-muted max-w-2xl mx-auto leading-relaxed">
              NeuraDesk transforms how you collect, understand, and act on information.
              Upload documents, ask questions, and get grounded AI answers with source citations.
            </p>
            <div className="mt-10 flex items-center justify-center gap-4">
              <Link href="/register">
                <Button size="lg" className="gap-2">
                  Start Free <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link href="/login">
                <Button variant="outline" size="lg">View Demo</Button>
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      <section id="features" className="py-20 px-6">
        <div className="mx-auto max-w-7xl">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold">Everything you need for research</h2>
            <p className="text-muted mt-3">Powerful features built for knowledge workers</p>
          </div>
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {features.map((feature, i) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.1 }}
                viewport={{ once: true }}
                className="glass rounded-2xl p-6 hover:bg-white/5 transition-all"
              >
                <div className="h-10 w-10 rounded-xl bg-primary/10 flex items-center justify-center mb-4">
                  <feature.icon className="h-5 w-5 text-primary" />
                </div>
                <h3 className="font-semibold mb-2">{feature.title}</h3>
                <p className="text-sm text-muted leading-relaxed">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      <section id="pricing" className="py-20 px-6">
        <div className="mx-auto max-w-5xl">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold">Simple, transparent pricing</h2>
            <p className="text-muted mt-3">Start free, upgrade when you need more</p>
          </div>
          <div className="grid gap-6 md:grid-cols-3">
            {plans.map((plan) => (
              <div
                key={plan.name}
                className={`glass rounded-2xl p-8 ${plan.popular ? "ring-2 ring-primary" : ""}`}
              >
                {plan.popular && (
                  <span className="text-xs font-medium text-primary bg-primary/10 px-3 py-1 rounded-full">
                    Most Popular
                  </span>
                )}
                <h3 className="text-xl font-bold mt-4">{plan.name}</h3>
                <p className="text-3xl font-bold mt-2">
                  {plan.price}<span className="text-sm text-muted font-normal">/mo</span>
                </p>
                <ul className="mt-6 space-y-3">
                  {plan.features.map((f) => (
                    <li key={f} className="flex items-center gap-2 text-sm text-muted">
                      <Check className="h-4 w-4 text-success shrink-0" /> {f}
                    </li>
                  ))}
                </ul>
                <Link href="/register" className="block mt-8">
                  <Button variant={plan.popular ? "default" : "outline"} className="w-full">
                    Get Started
                  </Button>
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="py-20 px-6">
        <div className="mx-auto max-w-3xl text-center glass rounded-3xl p-12">
          <h2 className="text-3xl font-bold">Ready to supercharge your research?</h2>
          <p className="text-muted mt-3 mb-8">Join knowledge workers who trust NeuraDesk</p>
          <Link href="/register">
            <Button size="lg" className="gap-2">
              Get Started Free <ArrowRight className="h-4 w-4" />
            </Button>
          </Link>
        </div>
      </section>

      <footer className="border-t border-border py-8 px-6">
        <div className="mx-auto max-w-7xl flex items-center justify-between text-sm text-muted">
          <div className="flex items-center gap-2">
            <Brain className="h-5 w-5 text-primary" />
            <span>NeuraDesk</span>
          </div>
          <p>&copy; 2026 NeuraDesk. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}
