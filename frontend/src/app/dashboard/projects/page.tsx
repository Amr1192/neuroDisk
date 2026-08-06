"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Plus, FolderKanban, Trash2, Loader2 } from "lucide-react";
import { projectsApi, type Project } from "@/lib/api/client";
import { GlassCard, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export default function ProjectsPage() {
  const [showCreate, setShowCreate] = useState(false);
  const [name, setName] = useState("");
  const [confirmId, setConfirmId] = useState<string | null>(null);
  const router = useRouter();
  const queryClient = useQueryClient();

  const { data: projects } = useQuery({
    queryKey: ["projects"],
    queryFn: () => projectsApi.list().then((r) => r.data.data),
  });

  const createProject = useMutation({
    mutationFn: (name: string) => projectsApi.create({ name }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects"] });
      setShowCreate(false);
      setName("");
    },
  });

  const deleteProject = useMutation({
    mutationFn: (id: string) => projectsApi.remove(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects"] });
      setConfirmId(null);
    },
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Projects</h1>
          <p className="text-muted text-sm mt-1">Organize your research into projects</p>
        </div>
        <Button onClick={() => setShowCreate(true)}>
          <Plus className="h-4 w-4" /> New Project
        </Button>
      </div>

      {showCreate && (
        <GlassCard className="flex gap-3 items-end">
          <div className="flex-1">
            <label className="text-sm text-muted mb-1 block">Project name</label>
            <Input
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="My Research Project"
              onKeyDown={(e) => e.key === "Enter" && name && createProject.mutate(name)}
            />
          </div>
          <Button onClick={() => name && createProject.mutate(name)} disabled={!name}>
            Create
          </Button>
          <Button variant="ghost" onClick={() => setShowCreate(false)}>Cancel</Button>
        </GlassCard>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {projects?.map((project: Project) => (
          <GlassCard
            key={project.id}
            onClick={() => router.push(`/dashboard/projects/${project.id}`)}
            className="group relative hover:bg-white/5 transition-all cursor-pointer"
          >
            <div className="flex items-center gap-3">
              <div
                className="h-10 w-10 rounded-xl flex items-center justify-center shrink-0"
                style={{ backgroundColor: `${project.color}20` }}
              >
                <FolderKanban className="h-5 w-5" style={{ color: project.color }} />
              </div>
              <div className="min-w-0">
                <CardTitle className="text-base truncate">{project.name}</CardTitle>
                {project.description && (
                  <p className="text-xs text-muted mt-0.5 truncate">{project.description}</p>
                )}
              </div>
            </div>

            <button
              type="button"
              aria-label="Delete project"
              onClick={(e) => {
                e.stopPropagation();
                setConfirmId(project.id);
              }}
              className="absolute top-3 right-3 p-2 rounded-lg text-muted opacity-0 group-hover:opacity-100 hover:text-danger hover:bg-danger/10 transition-all"
            >
              <Trash2 className="h-4 w-4" />
            </button>

            {confirmId === project.id && (
              <div
                onClick={(e) => e.stopPropagation()}
                className="absolute inset-0 rounded-2xl bg-background/90 backdrop-blur-sm flex flex-col items-center justify-center gap-3 p-4 text-center"
              >
                <p className="text-sm">
                  Delete <span className="font-semibold">{project.name}</span>?
                </p>
                <div className="flex gap-2">
                  <Button
                    variant="destructive"
                    onClick={() => deleteProject.mutate(project.id)}
                    disabled={deleteProject.isPending}
                  >
                    {deleteProject.isPending ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <Trash2 className="h-4 w-4" />
                    )}
                    Delete
                  </Button>
                  <Button variant="ghost" onClick={() => setConfirmId(null)}>
                    Cancel
                  </Button>
                </div>
              </div>
            )}
          </GlassCard>
        ))}
      </div>

      {projects?.length === 0 && (
        <GlassCard className="text-center py-12">
          <FolderKanban className="h-12 w-12 text-muted mx-auto mb-4" />
          <CardTitle>No projects yet</CardTitle>
          <p className="text-muted text-sm mt-2">Create a project to organize your research</p>
        </GlassCard>
      )}
    </div>
  );
}
