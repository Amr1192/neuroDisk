"use client";

import { useAuthStore } from "@/stores/auth";
import { formatBytes } from "@/lib/utils";
import { GlassCard, CardTitle } from "@/components/ui/card";

export default function SettingsPage() {
  const user = useAuthStore((s) => s.user);

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="text-muted text-sm mt-1">Manage your account and preferences</p>
      </div>

      <GlassCard>
        <CardTitle className="mb-4">Profile</CardTitle>
        <div className="space-y-3">
          <div>
            <label className="text-xs text-muted">Full Name</label>
            <p className="font-medium">{user?.full_name}</p>
          </div>
          <div>
            <label className="text-xs text-muted">Email</label>
            <p className="font-medium">{user?.email}</p>
          </div>
          <div>
            <label className="text-xs text-muted">Role</label>
            <p className="font-medium capitalize">{user?.role.name}</p>
          </div>
        </div>
      </GlassCard>

      <GlassCard>
        <CardTitle className="mb-4">Storage</CardTitle>
        <div className="space-y-2">
          <div className="flex justify-between text-sm">
            <span className="text-muted">Used</span>
            <span>{formatBytes(user?.storage_used_bytes ?? 0)}</span>
          </div>
          <div className="h-2 rounded-full bg-white/5 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-primary to-accent"
              style={{
                width: `${Math.min(((user?.storage_used_bytes ?? 0) / (user?.storage_limit_bytes ?? 1)) * 100, 100)}%`,
              }}
            />
          </div>
          <p className="text-xs text-muted">
            {formatBytes(user?.storage_used_bytes ?? 0)} of {formatBytes(user?.storage_limit_bytes ?? 0)}
          </p>
        </div>
      </GlassCard>

      <GlassCard>
        <CardTitle className="mb-4">Preferences</CardTitle>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-sm">Theme</span>
            <span className="text-sm text-muted">Dark</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm">AI Model</span>
            <span className="text-sm text-muted">GPT-4o</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm">Email Notifications</span>
            <span className="text-sm text-muted">Enabled</span>
          </div>
        </div>
      </GlassCard>
    </div>
  );
}
