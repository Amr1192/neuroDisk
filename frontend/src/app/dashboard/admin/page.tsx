"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import { GlassCard, CardTitle } from "@/components/ui/card";
import { Shield, Users, FileText, HardDrive } from "lucide-react";
import { formatBytes } from "@/lib/utils";

export default function AdminPage() {
  const { data: analytics } = useQuery({
    queryKey: ["admin-analytics"],
    queryFn: () => api.get("/admin/analytics").then((r) => r.data.data),
  });

  const { data: users } = useQuery({
    queryKey: ["admin-users"],
    queryFn: () => api.get("/admin/users").then((r) => r.data.data),
  });

  const stats = [
    { label: "Total Users", value: analytics?.total_users ?? 0, icon: Users },
    { label: "Active Users", value: analytics?.active_users ?? 0, icon: Users },
    { label: "Documents", value: analytics?.total_documents ?? 0, icon: FileText },
    { label: "Storage", value: formatBytes(analytics?.total_storage_bytes ?? 0), icon: HardDrive },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <Shield className="h-7 w-7 text-primary" />
        <div>
          <h1 className="text-2xl font-bold">Admin Dashboard</h1>
          <p className="text-muted text-sm">System overview and user management</p>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <GlassCard key={stat.label}>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted">{stat.label}</p>
                <p className="text-2xl font-bold mt-1">{stat.value}</p>
              </div>
              <stat.icon className="h-5 w-5 text-primary" />
            </div>
          </GlassCard>
        ))}
      </div>

      <GlassCard>
        <CardTitle className="mb-4">Users</CardTitle>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border text-muted">
                <th className="text-left py-3 px-2">Name</th>
                <th className="text-left py-3 px-2">Email</th>
                <th className="text-left py-3 px-2">Role</th>
                <th className="text-left py-3 px-2">Status</th>
              </tr>
            </thead>
            <tbody>
              {users?.map((user: { id: string; full_name: string; email: string; role: { name: string }; is_active: boolean }) => (
                <tr key={user.id} className="border-b border-border/50">
                  <td className="py-3 px-2">{user.full_name}</td>
                  <td className="py-3 px-2 text-muted">{user.email}</td>
                  <td className="py-3 px-2 capitalize">{user.role.name}</td>
                  <td className="py-3 px-2">
                    <span className={user.is_active ? "text-success" : "text-danger"}>
                      {user.is_active ? "Active" : "Inactive"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </GlassCard>
    </div>
  );
}
