"use client";

import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Search, Loader2 } from "lucide-react";
import { searchApi, type SearchResult } from "@/lib/api/client";
import { GlassCard } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);

  const search = useMutation({
    mutationFn: (q: string) => searchApi.semantic(q).then((r) => r.data.data),
    onSuccess: (data) => setResults(data),
  });

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold">Semantic Search</h1>
        <p className="text-muted text-sm mt-1">Search across all your documents using AI</p>
      </div>

      <div className="flex gap-3">
        <Input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search your knowledge base..."
          onKeyDown={(e) => e.key === "Enter" && query && search.mutate(query)}
        />
        <Button onClick={() => query && search.mutate(query)} disabled={search.isPending}>
          {search.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />}
        </Button>
      </div>

      <div className="space-y-3">
        {results.map((result) => (
          <GlassCard key={result.chunk_id}>
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-primary">{result.document_title}</span>
              <span className="text-xs text-muted">
                {Math.round(result.relevance_score * 100)}% match
              </span>
            </div>
            <p className="text-sm text-muted leading-relaxed">{result.content}</p>
          </GlassCard>
        ))}
      </div>
    </div>
  );
}
