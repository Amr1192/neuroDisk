"use client";

import { useState, useRef, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import { Send, Plus, Brain, Loader2 } from "lucide-react";
import { chatsApi, type Chat, type Message } from "@/lib/api/client";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/input";
import { GlassCard } from "@/components/ui/card";
import { cn } from "@/lib/utils";

function ConfidenceBadge({ score }: { score?: number }) {
  if (score === undefined) return null;
  const color = score >= 0.8 ? "text-success" : score >= 0.5 ? "text-warning" : "text-danger";
  const label = score >= 0.8 ? "High" : score >= 0.5 ? "Medium" : "Low";
  return (
    <span className={cn("text-xs font-medium px-2 py-0.5 rounded-full bg-white/5", color)}>
      {label} confidence ({Math.round(score * 100)}%)
    </span>
  );
}

function ChatMessage({ message }: { message: Message }) {
  const isUser = message.role === "user";
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn("flex gap-3", isUser && "flex-row-reverse")}
    >
      <div
        className={cn(
          "flex h-8 w-8 shrink-0 items-center justify-center rounded-xl",
          isUser ? "bg-primary/20" : "bg-accent/20"
        )}
      >
        {isUser ? (
          <span className="text-xs font-bold text-primary">You</span>
        ) : (
          <Brain className="h-4 w-4 text-accent" />
        )}
      </div>
      <div className={cn("max-w-[75%] space-y-2", isUser && "text-right")}>
        <div
          className={cn(
            "rounded-2xl px-4 py-3 text-sm leading-relaxed",
            isUser ? "bg-primary text-white" : "glass"
          )}
        >
          <p className="whitespace-pre-wrap">{message.content}</p>
        </div>
        {!isUser && (
          <div className="flex items-center gap-2 flex-wrap">
            <ConfidenceBadge score={message.confidence_score} />
            {message.citations?.map((c, i) => (
              <span key={i} className="text-xs text-muted bg-white/5 px-2 py-0.5 rounded-full">
                Source {i + 1}
              </span>
            ))}
          </div>
        )}
      </div>
    </motion.div>
  );
}

export default function ChatPage() {
  const [activeChatId, setActiveChatId] = useState<string | null>(null);
  const [input, setInput] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const queryClient = useQueryClient();

  const { data: chats } = useQuery({
    queryKey: ["chats"],
    queryFn: () => chatsApi.list().then((r) => r.data.data),
  });

  const { data: activeChat, isLoading: chatLoading } = useQuery({
    queryKey: ["chat", activeChatId],
    queryFn: () => chatsApi.get(activeChatId!).then((r) => r.data.data),
    enabled: !!activeChatId,
  });

  const createChat = useMutation({
    mutationFn: () => chatsApi.create({ title: "New Chat" }),
    onSuccess: (res) => {
      setActiveChatId(res.data.data.id);
      queryClient.invalidateQueries({ queryKey: ["chats"] });
    },
  });

  const sendMessage = useMutation({
    mutationFn: (content: string) => chatsApi.sendMessage(activeChatId!, content),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["chat", activeChatId] });
      queryClient.invalidateQueries({ queryKey: ["chats"] });
      setInput("");
    },
  });

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [activeChat?.messages]);

  const handleSend = () => {
    if (!input.trim() || !activeChatId) return;
    sendMessage.mutate(input.trim());
  };

  return (
    <div className="flex h-[calc(100vh-7rem)] gap-4">
      <GlassCard className="w-64 shrink-0 flex flex-col p-0 overflow-hidden">
        <div className="p-4 border-b border-border">
          <Button
            onClick={() => createChat.mutate()}
            className="w-full"
            disabled={createChat.isPending}
          >
            <Plus className="h-4 w-4" /> New Chat
          </Button>
        </div>
        <div className="flex-1 overflow-y-auto p-2 space-y-1">
          {chats?.map((chat: Chat) => (
            <button
              key={chat.id}
              onClick={() => setActiveChatId(chat.id)}
              className={cn(
                "w-full text-left rounded-xl px-3 py-2.5 text-sm transition-all truncate",
                activeChatId === chat.id
                  ? "bg-primary/15 text-primary"
                  : "text-muted hover:bg-white/5 hover:text-foreground"
              )}
            >
              {chat.title}
            </button>
          ))}
        </div>
      </GlassCard>

      <div className="flex-1 flex flex-col glass rounded-2xl overflow-hidden">
        {!activeChatId ? (
          <div className="flex-1 flex flex-col items-center justify-center text-center p-8">
            <Brain className="h-16 w-16 text-primary/50 mb-4" />
            <h2 className="text-xl font-semibold mb-2">Start a conversation</h2>
            <p className="text-muted text-sm max-w-md">
              Ask questions about your documents, get summaries, extract action items, and more.
            </p>
            <Button onClick={() => createChat.mutate()} className="mt-6">
              <Plus className="h-4 w-4" /> New Chat
            </Button>
          </div>
        ) : (
          <>
            <div className="flex-1 overflow-y-auto p-6 space-y-6">
              {chatLoading ? (
                <div className="flex justify-center py-12">
                  <Loader2 className="h-6 w-6 animate-spin text-primary" />
                </div>
              ) : (
                <AnimatePresence>
                  {activeChat?.messages?.map((msg) => (
                    <ChatMessage key={msg.id} message={msg} />
                  ))}
                </AnimatePresence>
              )}
              {sendMessage.isPending && (
                <div className="flex gap-3">
                  <div className="h-8 w-8 rounded-xl bg-accent/20 flex items-center justify-center">
                    <Loader2 className="h-4 w-4 animate-spin text-accent" />
                  </div>
                  <div className="glass rounded-2xl px-4 py-3 text-sm text-muted">
                    Thinking...
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            <div className="border-t border-border p-4">
              <div className="flex gap-3">
                <Textarea
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && !e.shiftKey) {
                      e.preventDefault();
                      handleSend();
                    }
                  }}
                  placeholder="Ask anything about your documents..."
                  className="min-h-[44px] max-h-32"
                  rows={1}
                />
                <Button
                  onClick={handleSend}
                  disabled={!input.trim() || sendMessage.isPending}
                  size="icon"
                  className="shrink-0"
                >
                  <Send className="h-4 w-4" />
                </Button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
