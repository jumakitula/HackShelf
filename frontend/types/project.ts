export type VerificationStatus = 'approved' | 'flagged' | 'pending';
export type AwardTier = 'grand_prize' | 'category_winner' | 'sponsor_award' | 'finalist';
export type FactLabel = 'documented' | 'observation' | 'mixed';

export interface SourceInfo {
  source_name: string;
  source_url: string;
  retrieved_at: string;
  license_note?: string | null;
  is_demo_fixture: boolean;
}

export interface CaseStudySection {
  order: number;
  slug: string;
  title: string;
  content: string;
  bullets: string[];
  fact_label: FactLabel;
}

export interface ProjectSummary {
  id: string;
  title: string;
  hackathon_name: string;
  year: number;
  award: string;
  award_tier: AwardTier;
  category: string;
  subtitle: string;
  short_description: string;
  technologies: string[];
  reading_time_minutes: number;
  section_count: number;
  original_url: string;
  github_url?: string | null;
  demo_url?: string | null;
  source: SourceInfo;
  verification_status: VerificationStatus;
  verification_score: number;
  processing_mode: 'groq_llm' | 'deterministic_grounded';
  featured: boolean;
  created_at: string;
}

export interface ProjectRecord extends Omit<ProjectSummary, 'section_count'> {
  content_sections: CaseStudySection[];
  verification_notes: string;
}

export interface ProjectsResponse {
  items: ProjectSummary[];
  total: number;
  available_years: number[];
  available_awards: string[];
}

export interface HackathonSummary {
  name: string;
  project_count: number;
  years: number[];
}

export interface CategorySummary {
  name: string;
  count: number;
  kind: 'category' | 'technology';
}

export type ReaderThemeKey = 'light' | 'sepia' | 'dark';

export interface ReadingProgressEntry {
  projectId: string;
  title: string;
  hackathonName: string;
  year: number;
  category: string;
  award: string;
  sectionIndex: number;
  sectionTitle: string;
  totalSections: number;
  percent: number;
  updatedAt: string;
}

export interface SectionBookmark {
  id: string;
  projectId: string;
  projectTitle: string;
  sectionSlug: string;
  sectionTitle: string;
  sectionIndex: number;
  createdAt: string;
}

export interface ReaderPreferences {
  theme: ReaderThemeKey;
  fontSize: number;
}
