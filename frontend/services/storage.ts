import AsyncStorage from '@react-native-async-storage/async-storage';
import {
  ReaderPreferences,
  ReadingProgressEntry,
  SectionBookmark,
} from '@/types/project';

const KEYS = {
  savedIds: '@hackshelf/saved_project_ids',
  progress: '@hackshelf/reading_progress',
  bookmarks: '@hackshelf/section_bookmarks',
  preferences: '@hackshelf/reader_preferences',
};

const DEFAULT_PREFERENCES: ReaderPreferences = {
  theme: 'light',
  fontSize: 18,
};

async function readJson<T>(key: string, fallback: T): Promise<T> {
  try {
    const raw = await AsyncStorage.getItem(key);
    if (!raw) return fallback;
    return JSON.parse(raw) as T;
  } catch {
    return fallback;
  }
}

async function writeJson<T>(key: string, value: T): Promise<void> {
  try {
    await AsyncStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Non-fatal in private browsing or restricted storage environments
  }
}

export function loadSavedIds(): Promise<string[]> {
  return readJson<string[]>(KEYS.savedIds, []);
}

export function saveSavedIds(ids: string[]): Promise<void> {
  return writeJson(KEYS.savedIds, ids);
}

export function loadReadingProgress(): Promise<Record<string, ReadingProgressEntry>> {
  return readJson<Record<string, ReadingProgressEntry>>(KEYS.progress, {});
}

export function saveReadingProgress(map: Record<string, ReadingProgressEntry>): Promise<void> {
  return writeJson(KEYS.progress, map);
}

export function loadSectionBookmarks(): Promise<SectionBookmark[]> {
  return readJson<SectionBookmark[]>(KEYS.bookmarks, []);
}

export function saveSectionBookmarks(items: SectionBookmark[]): Promise<void> {
  return writeJson(KEYS.bookmarks, items);
}

export function loadReaderPreferences(): Promise<ReaderPreferences> {
  return readJson<ReaderPreferences>(KEYS.preferences, DEFAULT_PREFERENCES);
}

export function saveReaderPreferences(prefs: ReaderPreferences): Promise<void> {
  return writeJson(KEYS.preferences, prefs);
}
