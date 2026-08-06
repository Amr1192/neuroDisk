"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import {
  LayoutDashboard,
  MessageSquare,
  FileText,
  FolderKanban,
  Search,
  Bookmark,
  Settings,
  Bell,
  ChevronLeft,
  Brain,
  BarChart3,
  Shield,
  CheckCheck,
  CheckCircle,
  AlertCircle,
} from "lucide-react";
import { cn, formatDate } from "@/lib/utils";
import { useUIStore } from "@/stores/auth";
import { useAuthStore } from "@/stores/auth";
import { notificationsApi, type Notification } from "@/lib/api/client";

const navItems = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/dashboard/chat", label: "Chat", icon: MessageSquare },
  { href: "/dashboard/documents", label: "Documents", icon: FileText },
  { href: "/dashboard/projects", label: "Projects", icon: FolderKanban },
  { href: "/dashboard/search", label: "Search", icon: Search },
  { href: "/dashboard/bookmarks", label: "Bookmarks", icon: Bookmark },
  { href: "/dashboard/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/dashboard/settings", label: "Settings", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();
  const { sidebarOpen, toggleSidebar } = useUIStore();
  const user = useAuthStore((s) => s.user);

  return (
    <motion.aside
      animate={{ width: sidebarOpen ? 260 : 72 }}
      transition={{ duration: 0.2 }}
      className="fixed left-0 top-0 z-40 flex h-screen flex-col border-r border-border bg-card/50 backdrop-blur-xl"
    >
      <div className="flex h-16 items-center gap-3 px-4 border-b border-border">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary/20">
          <Brain className="h-5 w-5 text-primary" />
        </div>
        {sidebarOpen && (
          <motion.span
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-lg font-bold gradient-text"
          >
            NeuraDesk
          </motion.span>
        )}
        <button
          onClick={toggleSidebar}
          className="ml-auto rounded-lg p-1.5 hover:bg-white/5 text-muted"
        >
          <ChevronLeft className={cn("h-4 w-4 transition-transform", !sidebarOpen && "rotate-180")} />
        </button>
      </div>

      <nav className="flex-1 space-y-1 p-3 overflow-y-auto">
        {navItems.map((item) => {
          const isActive = pathname === item.href || pathname.startsWith(item.href + "/");
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all",
                isActive
                  ? "bg-primary/15 text-primary"
                  : "text-muted hover:bg-white/5 hover:text-foreground"
              )}
            >
              <item.icon className="h-5 w-5 shrink-0" />
              {sidebarOpen && <span>{item.label}</span>}
            </Link>
          );
        })}

        {user?.role.name === "admin" && (
          <Link
            href="/dashboard/admin"
            className={cn(
              "flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all",
              pathname.startsWith("/dashboard/admin")
                ? "bg-primary/15 text-primary"
                : "text-muted hover:bg-white/5 hover:text-foreground"
            )}
          >
            <Shield className="h-5 w-5 shrink-0" />
            {sidebarOpen && <span>Admin</span>}
          </Link>
        )}
      </nav>
    </motion.aside>
  );
}

function NotificationBell() {
  const [open, setOpen] = useState(false);
  const queryClient = useQueryClient();

  const { data: notifications } = useQuery({
    queryKey: ["notifications"],
    queryFn: () => notificationsApi.list().then((r) => r.data.data),
    refetchInterval: 20000,
  });

  const markRead = useMutation({
    mutationFn: (id: string) => notificationsApi.markRead(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const markAllRead = useMutation({
    mutationFn: () => notificationsApi.markAllRead(),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const unread = notifications?.filter((n) => !n.is_read).length ?? 0;

  return (
    <div className="relative">
      <button
        onClick={() => setOpen((v) => !v)}
        className="relative rounded-xl p-2 hover:bg-white/5 text-muted"
        aria-label="Notifications"
      >
        <Bell className="h-5 w-5" />
        {unread > 0 && (
          <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-accent px-1 text-[10px] font-bold text-white">
            {unread > 9 ? "9+" : unread}
          </span>
        )}
      </button>

      <AnimatePresence>
        {open && (
          <>
            <div className="fixed inset-0 z-40" onClick={() => setOpen(false)} />
            <motion.div
              initial={{ opacity: 0, y: -8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              className="absolute right-0 top-12 z-50 w-80 rounded-2xl border border-border bg-card shadow-xl overflow-hidden"
            >
              <div className="flex items-center justify-between px-4 py-3 border-b border-border">
                <span className="text-sm font-semibold">Notifications</span>
                {unread > 0 && (
                  <button
                    onClick={() => markAllRead.mutate()}
                    className="text-xs text-primary hover:underline inline-flex items-center gap-1"
                  >
                    <CheckCheck className="h-3.5 w-3.5" /> Mark all read
                  </button>
                )}
              </div>

              <div className="max-h-96 overflow-y-auto">
                {!notifications || notifications.length === 0 ? (
                  <div className="px-4 py-10 text-center text-sm text-muted">
                    <Bell className="h-8 w-8 mx-auto mb-2 opacity-50" />
                    No notifications yet
                  </div>
                ) : (
                  notifications.map((n: Notification) => {
                    const Icon = n.type === "document_failed" ? AlertCircle : CheckCircle;
                    const color = n.type === "document_failed" ? "text-danger" : "text-success";
                    return (
                      <button
                        key={n.id}
                        onClick={() => !n.is_read && markRead.mutate(n.id)}
                        className={cn(
                          "flex w-full items-start gap-3 px-4 py-3 text-left border-b border-border/50 hover:bg-white/5 transition-colors",
                          !n.is_read && "bg-primary/5"
                        )}
                      >
                        <Icon className={cn("h-4 w-4 mt-0.5 shrink-0", color)} />
                        <div className="min-w-0 flex-1">
                          <p className="text-sm font-medium truncate">{n.title}</p>
                          {n.message && (
                            <p className="text-xs text-muted mt-0.5 line-clamp-2">{n.message}</p>
                          )}
                          <p className="text-[10px] text-muted mt-1">{formatDate(n.created_at)}</p>
                        </div>
                        {!n.is_read && (
                          <span className="h-2 w-2 rounded-full bg-accent shrink-0 mt-1.5" />
                        )}
                      </button>
                    );
                  })
                )}
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </div>
  );
}

export function TopBar() {
  const user = useAuthStore((s) => s.user);
  const logout = useAuthStore((s) => s.logout);
  const { sidebarOpen } = useUIStore();

  return (
    <header
      className="sticky top-0 z-30 flex h-16 items-center gap-4 border-b border-border bg-background/80 backdrop-blur-xl px-6"
      style={{ marginLeft: sidebarOpen ? 260 : 72 }}
    >
      <div className="flex-1">
        <div className="relative max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" />
          <input
            placeholder="Search documents, chats..."
            className="h-9 w-full rounded-xl border border-border bg-card/50 pl-10 pr-4 text-sm placeholder:text-muted focus:outline-none focus:ring-2 focus:ring-primary/50"
          />
        </div>
      </div>

      <NotificationBell />

      <div className="flex items-center gap-3">
        <div className="h-8 w-8 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center text-xs font-bold">
          {user?.full_name?.charAt(0) || "U"}
        </div>
        <div className="hidden md:block">
          <p className="text-sm font-medium">{user?.full_name}</p>
          <p className="text-xs text-muted">{user?.email}</p>
        </div>
        <button
          onClick={() => logout()}
          className="text-xs text-muted hover:text-foreground ml-2"
        >
          Logout
        </button>
      </div>
    </header>
  );
}
