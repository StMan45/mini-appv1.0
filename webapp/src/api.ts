import { getTelegramInitData } from "./telegram";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

export type BrandProfile = {
  telegram_user_id?: number;
  brand_name: string;
  niche: string;
  audience: string;
  tone_of_voice: string;
  content_goals: string;
  visual_style: string;
  constraints: string;
};

export type SavedLink = {
  id: number;
  url: string;
  description: string;
  created_at: string;
};

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-Telegram-Init-Data": getTelegramInitData(),
      ...(options.headers || {})
    }
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

export function getProfile(): Promise<BrandProfile> {
  return request<BrandProfile>("/api/profile");
}

export function saveProfile(profile: BrandProfile): Promise<BrandProfile> {
  return request<BrandProfile>("/api/profile", {
    method: "POST",
    body: JSON.stringify(profile)
  });
}

export function generateIdeas(topic: string, goal: string): Promise<{ result: string }> {
  return request<{ result: string }>("/api/ideas", {
    method: "POST",
    body: JSON.stringify({ topic, goal })
  });
}

export function generateStory(topic: string, goal: string): Promise<{ result: string }> {
  return request<{ result: string }>("/api/story", {
    method: "POST",
    body: JSON.stringify({ topic, goal })
  });
}

export function generateReel(topic: string, goal: string): Promise<{ result: string }> {
  return request<{ result: string }>("/api/reel", {
    method: "POST",
    body: JSON.stringify({ topic, goal })
  });
}

export function listLinks(): Promise<SavedLink[]> {
  return request<SavedLink[]>("/api/links");
}

export function saveLink(url: string, description: string): Promise<SavedLink> {
  return request<SavedLink>("/api/links", {
    method: "POST",
    body: JSON.stringify({ url, description })
  });
}

export function deleteLink(id: number): Promise<void> {
  return request<void>(`/api/links/${id}`, { method: "DELETE" });
}
