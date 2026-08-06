"use client";

import { useCallback, useRef, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import {
  ArrowLeft,
  Upload,
  FileText,
  Trash2,
  Loader2,
  CheckCircle,
  AlertCircle,
  Clock,
  FolderKanban,
  Bookmark,
  BookmarkCheck,
} from "lucide-react";
import { documentsApi, projectsApi, bookmarksApi, type Document, type BookmarkItem } from "@/lib/api/client";
import { formatBytes, formatDate, cn } from "@/lib/utils";
import { GlassCard, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

const statusConfig = {
  pending: { icon: Clock, color: "text-warning", label: "Pending" },
  processing: { icon: Loader2, color: "text-accent", label: "Processing" },
  ready: { icon: CheckCircle, color: "text-success", label: "Ready" },
  failed: { icon: AlertCircle, color: "text-danger", label: "Failed" },
};

function DocumentCard({
  doc,
  onDelete,
  isBookmarked,
  onToggleBookmark,
}: {
  doc: Document;
  onDelete: (id: string) => void;
  isBookmarked: boolean;
  onToggleBookmark: (doc: Document) => void;
}) {
  const status = statusConfig[doc.status as keyof typeof statusConfig] || statusConfig.pending;
  const StatusIcon = status.icon;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="glass rounded-2xl p-5 hover:bg-white/5 transition-all group"
    >
      <div className="flex items-start gap-4">
        <div className="h-12 w-12 rounded-xl bg-primary/10 flex items-center justify-center shrink-0">
          <FileText className="h-6 w-6 text-primary" />
        </div>
        <div className="flex-1 min-w-0">
          <h3 className="font-medium truncate">{doc.title}</h3>
          <p className="text-xs text-muted mt-0.5">
            {doc.file_type.toUpperCase()} · {formatBytes(doc.file_size_bytes)} · {formatDate(doc.created_at)}
          </p>
          <div className="flex items-center gap-2 mt-2">
            <StatusIcon className={cn("h-3.5 w-3.5", status.color, doc.status === "processing" && "animate-spin")} />
            <span className={cn("text-xs", status.color)}>{status.label}</span>
            {doc.word_count && (
              <span className="text-xs text-muted">· {doc.word_count.toLocaleString()} words</span>
            )}
          </div>
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={() => onToggleBookmark(doc)}
            aria-label={isBookmarked ? "Remove bookmark" : "Bookmark document"}
            className={cn(
              "p-2 rounded-lg transition-all hover:bg-white/5",
              isBookmarked
                ? "text-primary opacity-100"
                : "text-muted opacity-0 group-hover:opacity-100 hover:text-primary"
            )}
          >
            {isBookmarked ? <BookmarkCheck className="h-4 w-4" /> : <Bookmark className="h-4 w-4" />}
          </button>
          <button
            onClick={() => onDelete(doc.id)}
            aria-label="Delete document"
            className="opacity-0 group-hover:opacity-100 p-2 rounded-lg hover:bg-danger/10 text-muted hover:text-danger transition-all"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>
      </div>
    </motion.div>
  );
}

export default function ProjectDetailPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.id as string;
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const queryClient = useQueryClient();

  const { data: project } = useQuery({
    queryKey: ["projects"],
    queryFn: () => projectsApi.list().then((r) => r.data.data),
    select: (list) => list.find((p) => p.id === projectId),
  });

  const { data: documents, isLoading } = useQuery({
    queryKey: ["documents", { project_id: projectId }],
    queryFn: () => documentsApi.list({ project_id: projectId }).then((r) => r.data.data),
    refetchInterval: 5000,
  });

  const uploadMutation = useMutation({
    mutationFn: (file: File) => documentsApi.upload(file, projectId),
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: ["documents", { project_id: projectId }] }),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => documentsApi.delete(id),
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: ["documents", { project_id: projectId }] }),
  });

  const { data: bookmarks } = useQuery({
    queryKey: ["bookmarks"],
    queryFn: () => bookmarksApi.list().then((r) => r.data.data),
  });

  const bookmarkByDoc = new Map(
    (bookmarks ?? [])
      .filter((b: BookmarkItem) => b.resource_type === "document")
      .map((b: BookmarkItem) => [b.resource_id, b.id])
  );

  const toggleBookmark = useMutation({
    mutationFn: (doc: Document) => {
      const existingId = bookmarkByDoc.get(doc.id);
      if (existingId) return bookmarksApi.remove(existingId);
      return bookmarksApi.create({
        resource_type: "document",
        resource_id: doc.id,
        title: doc.title,
      });
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["bookmarks"] }),
  });

  const handleFiles = useCallback(
    (files: FileList | null) => {
      if (!files) return;
      Array.from(files).forEach((file) => uploadMutation.mutate(file));
    },
    [uploadMutation]
  );

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      handleFiles(e.dataTransfer.files);
    },
    [handleFiles]
  );

  return (
    <div className="space-y-6">
      <button
        onClick={() => router.push("/dashboard/projects")}
        className="inline-flex items-center gap-2 text-sm text-muted hover:text-foreground transition-colors"
      >
        <ArrowLeft className="h-4 w-4" /> Back to Projects
      </button>

      <div className="flex items-center gap-3">
        <div
          className="h-11 w-11 rounded-xl flex items-center justify-center shrink-0"
          style={{ backgroundColor: `${project?.color ?? "#4F46E5"}20` }}
        >
          <FolderKanban className="h-6 w-6" style={{ color: project?.color ?? "#4F46E5" }} />
        </div>
        <div>
          <h1 className="text-2xl font-bold">{project?.name ?? "Project"}</h1>
          <p className="text-muted text-sm mt-0.5">
            {project?.description || "Documents in this project"}
          </p>
        </div>
      </div>

      <div
        onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={onDrop}
        className={cn(
          "border-2 border-dashed rounded-2xl p-12 text-center transition-all",
          isDragging ? "border-primary bg-primary/5" : "border-border hover:border-primary/50"
        )}
      >
        <Upload className="h-10 w-10 text-muted mx-auto mb-4" />
        <p className="font-medium mb-1">Drop files here or click to upload into this project</p>
        <p className="text-sm text-muted mb-4">PDF, DOCX, TXT, Markdown, CSV, PowerPoint</p>
        <input
          ref={fileInputRef}
          type="file"
          multiple
          className="hidden"
          accept=".pdf,.docx,.txt,.md,.csv,.pptx,.ppt"
          onChange={(e) => {
            handleFiles(e.target.files);
            e.target.value = "";
          }}
        />
        <Button
          type="button"
          disabled={uploadMutation.isPending}
          onClick={() => fileInputRef.current?.click()}
        >
          {uploadMutation.isPending ? (
            <><Loader2 className="h-4 w-4 animate-spin" /> Uploading...</>
          ) : (
            <><Upload className="h-4 w-4" /> Choose Files</>
          )}
        </Button>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="h-6 w-6 animate-spin text-primary" />
        </div>
      ) : documents?.length === 0 ? (
        <GlassCard className="text-center py-12">
          <FileText className="h-12 w-12 text-muted mx-auto mb-4" />
          <CardTitle>No documents in this project</CardTitle>
          <p className="text-muted text-sm mt-2">Upload a document above to add it here</p>
        </GlassCard>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {documents?.map((doc) => (
            <DocumentCard
              key={doc.id}
              doc={doc}
              onDelete={(id) => deleteMutation.mutate(id)}
              isBookmarked={bookmarkByDoc.has(doc.id)}
              onToggleBookmark={(d) => toggleBookmark.mutate(d)}
            />
          ))}
        </div>
      )}
    </div>
  );
}
