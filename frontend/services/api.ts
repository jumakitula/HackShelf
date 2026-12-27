import {
  CategorySummary,
  HackathonSummary,
  ProjectRecord,
  ProjectsResponse,
} from '@/types/project';

const DEFAULT_API_BASE = 'http://localhost:8000';

export const API_BASE_URL = (
  process.env.EXPO_PUBLIC_API_URL || DEFAULT_API_BASE
).replace(/\/+$/, '');

export interface ProjectQueryParams {
  search?: string;
  hackathon?: string;
  year?: number | null;
  technology?: string;
  category?: string;
  award?: string;
  featured?: boolean;
}

async function requestJson<T>(path: string, timeoutMs = 10000): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      signal: controller.signal,
      headers: { Accept: 'application/json' },
    });
    if (!response.ok) {
      const detail = await response.text().catch(() => '');
      throw new Error(`HTTP ${response.status}${detail ? `: ${detail}` : ''}`);
    }
    return (await response.json()) as T;
  } finally {
    clearTimeout(timer);
  }
}

export function fetchProjects(params: ProjectQueryParams = {}): Promise<ProjectsResponse> {
  const query = new URLSearchParams();
  if (params.search?.trim()) query.set('search', params.search.trim());
  if (params.hackathon?.trim()) query.set('hackathon', params.hackathon.trim());
  if (params.year) query.set('year', String(params.year));
  if (params.technology?.trim()) query.set('technology', params.technology.trim());
  if (params.category?.trim()) query.set('category', params.category.trim());
  if (params.award?.trim()) query.set('award', params.award.trim());
  if (params.featured) query.set('featured', 'true');
  const qs = query.toString();
  return requestJson<ProjectsResponse>(`/api/projects${qs ? `?${qs}` : ''}`);
}

export function fetchProjectById(id: string): Promise<ProjectRecord> {
  return requestJson<ProjectRecord>(`/api/projects/${encodeURIComponent(id)}`);
}

export function fetchHackathons(): Promise<HackathonSummary[]> {
  return requestJson<HackathonSummary[]>('/api/hackathons');
}

export function fetchCategories(): Promise<CategorySummary[]> {
  return requestJson<CategorySummary[]>('/api/categories');
}
