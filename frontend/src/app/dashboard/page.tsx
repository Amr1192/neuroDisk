"use client";

import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { FileText, MessageSquare, FolderKanban, HardDrive, Sparkles } from "lucide-react";
import Link from "next/link";
import { analyticsApi } from "@/lib/api/client";
import { formatBytes } from "@/lib/utils";
import { GlassCard, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

const statIcons = {
  documents: FileText,
  chats: MessageSquare,
  projects: FolderKanban,
  storage: HardDrive,
};

export default function DashboardPage() {
  const { data: analytics } = useQuery({
    queryKey: ["analytics"],
    queryFn: () => analyticsApi.overview().then((r) => r.data.data),
  });

  const stats = [
    { label: "Documents", value: analytics?.total_documents ?? 0, icon: statIcons.documents, href: "/dashboard/documents" },
    { label: "Chats", value: analytics?.total_chats ?? 0, icon: statIcons.chats, href: "/dashboard/chat" },
    { label: "Projects", value: analytics?.total_projects ?? 0, icon: statIcons.projects, href: "/dashboard/projects" },
    { label: "Storage Used", value: formatBytes(analytics?.storage_used_bytes ?? 0), icon: statIcons.storage, href: "/dashboard/settings" },
  ];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Welcome back</h1>
        <p className="text-muted mt-1">Your intelligent research workspace</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat, i) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
          >
            <Link href={stat.href}>
              <GlassCard className="hover:bg-white/5 transition-all cursor-pointer group">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-muted">{stat.label}</p>
                    <p className="text-2xl font-bold mt-1">{stat.value}</p>
                  </div>
                  <div className="h-10 w-10 rounded-xl bg-primary/10 flex items-center justify-center group-hover:bg-primary/20 transition-colors">
                    <stat.icon className="h-5 w-5 text-primary" />
                  </div>
                </div>
              </GlassCard>
            </Link>
          </motion.div>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <GlassCard>
          <CardTitle className="mb-4">Quick Actions</CardTitle>
          <div className="grid gap-3 sm:grid-cols-2">
            <Link href="/dashboard/chat">
              <Button variant="glass" className="w-full justify-start h-auto py-4">
                <Sparkles className="h-5 w-5 text-accent" />
                <div className="text-left">
                  <p className="font-medium">Start AI Chat</p>
                  <p className="text-xs text-muted">Ask questions about your docs</p>
                </div>
              </Button>
            </Link>
            <Link href="/dashboard/documents">
              <Button variant="glass" className="w-full justify-start h-auto py-4">
                <FileText className="h-5 w-5 text-primary" />
                <div className="text-left">
                  <p className="font-medium">Upload Document</p>
                  <p className="text-xs text-muted">PDF, DOCX, and more</p>
                </div>
              </Button>
            </Link>
          </div>
        </GlassCard>

        <GlassCard>
          <CardTitle className="mb-4">AI Usage Today</CardTitle>
          <div className="space-y-3">
            <div className="flex justify-between text-sm">
              <span className="text-muted">Calls used</span>
              <span>{analytics?.ai_calls_today ?? 0} / {analytics?.ai_calls_limit ?? 50}</span>
            </div>
            <div className="h-2 rounded-full bg-white/5 overflow-hidden">
              <div
                className="h-full rounded-full bg-gradient-to-r from-primary to-accent transition-all"
                style={{
                  width: `${Math.min(((analytics?.ai_calls_today ?? 0) / (analytics?.ai_calls_limit ?? 50)) * 100, 100)}%`,
                }}
              />
            </div>
          </div>
        </GlassCard>
      </div>
    </div>
  );
}
