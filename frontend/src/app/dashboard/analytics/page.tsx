"use client";

import { useQuery } from "@tanstack/react-query";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";
import { analyticsApi } from "@/lib/api/client";
import { formatBytes } from "@/lib/utils";
import { GlassCard, CardTitle } from "@/components/ui/card";

const COLORS = ["#4F46E5", "#7C3AED", "#06B6D4", "#22C55E"];

export default function AnalyticsPage() {
  const { data: analytics } = useQuery({
    queryKey: ["analytics"],
    queryFn: () => analyticsApi.overview().then((r) => r.data.data),
  });

  const usageData = [
    { name: "Documents", value: analytics?.total_documents ?? 0 },
    { name: "Chats", value: analytics?.total_chats ?? 0 },
    { name: "Projects", value: analytics?.total_projects ?? 0 },
  ];

  const aiData = [
    { name: "Used", value: analytics?.ai_calls_today ?? 0 },
    { name: "Remaining", value: (analytics?.ai_calls_limit ?? 50) - (analytics?.ai_calls_today ?? 0) },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Analytics</h1>
        <p className="text-muted text-sm mt-1">Track your workspace usage and AI consumption</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <GlassCard>
          <CardTitle className="mb-4">Resource Overview</CardTitle>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={usageData}>
              <XAxis dataKey="name" stroke="#A1A1AA" fontSize={12} />
              <YAxis stroke="#A1A1AA" fontSize={12} />
              <Tooltip
                contentStyle={{ background: "#18181B", border: "1px solid rgba(255,255,255,0.08)", borderRadius: 12 }}
              />
              <Bar dataKey="value" fill="#4F46E5" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </GlassCard>

        <GlassCard>
          <CardTitle className="mb-4">AI Usage Today</CardTitle>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={aiData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={90}
                dataKey="value"
                label={({ name, value }) => `${name}: ${value}`}
              >
                {aiData.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{ background: "#18181B", border: "1px solid rgba(255,255,255,0.08)", borderRadius: 12 }}
              />
            </PieChart>
          </ResponsiveContainer>
        </GlassCard>
      </div>

      <GlassCard>
        <CardTitle className="mb-2">Storage</CardTitle>
        <p className="text-2xl font-bold">{formatBytes(analytics?.storage_used_bytes ?? 0)}</p>
        <p className="text-sm text-muted">used across all documents</p>
      </GlassCard>
    </div>
  );
}
