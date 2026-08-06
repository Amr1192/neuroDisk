"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Bookmark, FileText, MessageSquare, Trash2, Loader2 } from "lucide-react";
import Link from "next/link";
import { bookmarksApi, type BookmarkItem } from "@/lib/api/client";
import { formatDate } from "@/lib/utils";
import { GlassCard, CardTitle } from "@/components/ui/card";

function resourceHref(b: BookmarkItem): string {
  if (b.resource_type === "chat") return `/dashboard/chat?id=${b.resource_id}`;
  if (b.resource_type === "document") return `/dashboard/documents`;
  return "#";
}

export default function BookmarksPage() {
  const queryClient = useQueryClient();

  const { data: bookmarks, isLoading } = useQuery({
    queryKey: ["bookmarks"],
    queryFn: () => bookmarksApi.list().then((r) => r.data.data),
  });

  const removeBookmark = useMutation({
    mutationFn: (id: string) => bookmarksApi.remove(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["bookmarks"] }),
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Bookmarks</h1>
        <p className="text-muted text-sm mt-1">Your saved documents, chats, and messages</p>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="h-6 w-6 animate-spin text-primary" />
        </div>
      ) : !bookmarks || bookmarks.length === 0 ? (
        <GlassCard className="text-center py-12">
          <Bookmark className="h-12 w-12 text-muted mx-auto mb-4" />
          <CardTitle>No bookmarks yet</CardTitle>
          <p className="text-muted text-sm mt-2">
            Click the bookmark icon on a document to save it here
          </p>
        </GlassCard>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {bookmarks.map((b: BookmarkItem) => {
            const Icon = b.resource_type === "chat" ? MessageSquare : FileText;
            return (
              <motion.div
                key={b.id}
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="glass rounded-2xl p-5 hover:bg-white/5 transition-all group"
              >
                <div className="flex items-start gap-3">
                  <div className="h-10 w-10 rounded-xl bg-primary/10 flex items-center justify-center shrink-0">
                    <Icon className="h-5 w-5 text-primary" />
                  </div>
                  <div className="min-w-0 flex-1">
                    <Link href={resourceHref(b)}>
                      <h3 className="font-medium truncate hover:text-primary transition-colors">
                        {b.title}
                      </h3>
                    </Link>
                    <p className="text-xs text-muted mt-0.5 capitalize">
                      {b.resource_type} · {formatDate(b.created_at)}
                    </p>
                  </div>
                  <button
                    onClick={() => removeBookmark.mutate(b.id)}
                    aria-label="Remove bookmark"
                    className="opacity-0 group-hover:opacity-100 p-2 rounded-lg hover:bg-danger/10 text-muted hover:text-danger transition-all"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </motion.div>
            );
          })}
        </div>
      )}
    </div>
  );
}
