import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export const api = axios.create({
  baseURL: API_URL,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      const refreshToken = localStorage.getItem("refresh_token");
      if (refreshToken) {
        try {
          const { data } = await axios.post(`${API_URL}/auth/refresh`, {
            refresh_token: refreshToken,
          });
          localStorage.setItem("access_token", data.data.access_token);
          localStorage.setItem("refresh_token", data.data.refresh_token);
          original.headers.Authorization = `Bearer ${data.data.access_token}`;
          return api(original);
        } catch {
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");
          window.location.href = "/login";
        }
      }
    }
    return Promise.reject(error);
  }
);

export interface ApiResponse<T> {
  success: boolean;
  data: T;
  message?: string;
}

export interface PaginatedResponse<T> {
  success: boolean;
  data: T[];
  meta: { page: number; per_page: number; total: number; total_pages: number };
}

export const authApi = {
  register: (data: { email: string; password: string; full_name: string }) =>
    api.post<ApiResponse<User>>("/auth/register", data),
  login: (data: { email: string; password: string }) =>
    api.post<ApiResponse<{ access_token: string; refresh_token: string }>>("/auth/login", data),
  me: () => api.get<ApiResponse<User>>("/auth/me"),
  logout: (refresh_token: string) => api.post("/auth/logout", { refresh_token }),
};

export const documentsApi = {
  list: (params?: { page?: number; project_id?: string }) =>
    api.get<PaginatedResponse<Document>>("/documents", { params }),
  upload: (file: File, projectId?: string) => {
    const form = new FormData();
    form.append("file", file);
    if (projectId) form.append("project_id", projectId);
    return api.post<ApiResponse<Document>>("/documents/upload", form, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  delete: (id: string) => api.delete(`/documents/${id}`),
};

export const chatsApi = {
  list: () => api.get<PaginatedResponse<Chat>>("/chats"),
  create: (data: { title?: string; project_id?: string }) =>
    api.post<ApiResponse<Chat>>("/chats", data),
  get: (id: string) => api.get<ApiResponse<Chat>>(`/chats/${id}`),
  sendMessage: (chatId: string, content: string) =>
    api.post<ApiResponse<Message>>(`/chats/${chatId}/messages`, { content }),
  delete: (id: string) => api.delete(`/chats/${id}`),
};

export const projectsApi = {
  list: () => api.get<ApiResponse<Project[]>>("/projects"),
  create: (data: { name: string; description?: string }) =>
    api.post<ApiResponse<Project>>("/projects", data),
  remove: (id: string) => api.delete<ApiResponse>(`/projects/${id}`),
};

export const analyticsApi = {
  overview: () => api.get<ApiResponse<AnalyticsOverview>>("/analytics/overview"),
};

export const searchApi = {
  semantic: (query: string, projectId?: string) =>
    api.post<ApiResponse<SearchResult[]>>("/search/semantic", {
      query,
      project_id: projectId,
      top_k: 10,
    }),
};

export const notificationsApi = {
  list: () => api.get<ApiResponse<Notification[]>>("/notifications"),
  markRead: (id: string) => api.post<ApiResponse>(`/notifications/${id}/read`),
  markAllRead: () => api.post<ApiResponse>("/notifications/read-all"),
};

export const bookmarksApi = {
  list: () => api.get<ApiResponse<BookmarkItem[]>>("/bookmarks"),
  create: (data: { resource_type: string; resource_id: string; title: string }) =>
    api.post<ApiResponse<BookmarkItem>>("/bookmarks", data),
  remove: (id: string) => api.delete<ApiResponse>(`/bookmarks/${id}`),
};

export interface User {
  id: string;
  email: string;
  full_name: string;
  avatar_url?: string;
  role: { id: string; name: string };
  is_active: boolean;
  is_verified: boolean;
  storage_used_bytes: number;
  storage_limit_bytes: number;
  created_at: string;
}

export interface Document {
  id: string;
  title: string;
  filename: string;
  file_type: string;
  mime_type: string;
  file_size_bytes: number;
  status: string;
  page_count?: number;
  word_count?: number;
  project_id?: string;
  created_at: string;
  processed_at?: string;
}

export interface Chat {
  id: string;
  title: string;
  project_id?: string;
  is_archived: boolean;
  created_at: string;
  updated_at: string;
  messages?: Message[];
}

export interface Message {
  id: string;
  role: string;
  content: string;
  confidence_score?: number;
  citations?: Citation[];
  created_at: string;
}

export interface Citation {
  document_id: string;
  chunk_id: string;
  relevance_score?: number;
  excerpt?: string;
}

export interface Project {
  id: string;
  name: string;
  description?: string;
  color: string;
  icon: string;
  is_archived: boolean;
  created_at: string;
}

export interface AnalyticsOverview {
  total_documents: number;
  total_chats: number;
  total_projects: number;
  storage_used_bytes: number;
  ai_calls_today: number;
  ai_calls_limit: number;
}

export interface SearchResult {
  chunk_id: string;
  document_id: string;
  document_title: string;
  content: string;
  relevance_score: number;
  page_number?: number;
}

export interface Notification {
  id: string;
  type: string;
  title: string;
  message?: string;
  is_read: boolean;
  created_at: string;
}

export interface BookmarkItem {
  id: string;
  resource_type: string;
  resource_id: string;
  title: string;
  created_at: string;
}
