import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import {
  ReaderPreferences,
  ReaderThemeKey,
  ReadingProgressEntry,
  SectionBookmark,
} from '@/types/project';
import {
  loadReaderPreferences,
  loadReadingProgress,
  loadSavedIds,
  loadSectionBookmarks,
  saveReaderPreferences,
  saveReadingProgress,
  saveSavedIds,
  saveSectionBookmarks,
} from '@/services/storage';

interface ShelfContextValue {
  hydrated: boolean;
  savedIds: string[];
  progressMap: Record<string, ReadingProgressEntry>;
  bookmarks: SectionBookmark[];
  preferences: ReaderPreferences;
  isSaved: (projectId: string) => boolean;
  toggleSaved: (projectId: string) => void;
  updateProgress: (entry: Omit<ReadingProgressEntry, 'updatedAt' | 'percent'>) => void;
  isSectionBookmarked: (projectId: string, sectionSlug: string) => boolean;
  toggleSectionBookmark: (input: Omit<SectionBookmark, 'id' | 'createdAt'>) => void;
  removeBookmark: (bookmarkId: string) => void;
  setReaderTheme: (theme: ReaderThemeKey) => void;
  adjustFontSize: (delta: number) => void;
}

const ShelfContext = createContext<ShelfContextValue | null>(null);

export function ShelfProvider({ children }: { children: React.ReactNode }) {
  const [hydrated, setHydrated] = useState(false);
  const [savedIds, setSavedIds] = useState<string[]>([]);
  const [progressMap, setProgressMap] = useState<Record<string, ReadingProgressEntry>>({});
  const [bookmarks, setBookmarks] = useState<SectionBookmark[]>([]);
  const [preferences, setPreferences] = useState<ReaderPreferences>({
    theme: 'light',
    fontSize: 18,
  });

  useEffect(() => {
    let active = true;
    (async () => {
      const [ids, prog, bms, prefs] = await Promise.all([
        loadSavedIds(),
        loadReadingProgress(),
        loadSectionBookmarks(),
        loadReaderPreferences(),
      ]);
      if (!active) return;
      setSavedIds(ids);
      setProgressMap(prog);
      setBookmarks(bms);
      setPreferences(prefs);
      setHydrated(true);
    })();
    return () => {
      active = false;
    };
  }, []);

  const isSaved = useCallback((projectId: string) => savedIds.includes(projectId), [savedIds]);

  const toggleSaved = useCallback((projectId: string) => {
    setSavedIds((prev) => {
      const next = prev.includes(projectId)
        ? prev.filter((id) => id !== projectId)
        : [projectId, ...prev];
      void saveSavedIds(next);
      return next;
    });
  }, []);

  const updateProgress = useCallback(
    (entry: Omit<ReadingProgressEntry, 'updatedAt' | 'percent'>) => {
      const total = Math.max(1, entry.totalSections);
      const percent = Math.min(100, Math.round(((entry.sectionIndex + 1) / total) * 100));
      const full: ReadingProgressEntry = {
        ...entry,
        percent,
        updatedAt: new Date().toISOString(),
      };
      setProgressMap((prev) => {
        const next = { ...prev, [entry.projectId]: full };
        void saveReadingProgress(next);
        return next;
      });
    },
    []
  );

  const isSectionBookmarked = useCallback(
    (projectId: string, sectionSlug: string) =>
      bookmarks.some((b) => b.projectId === projectId && b.sectionSlug === sectionSlug),
    [bookmarks]
  );

  const toggleSectionBookmark = useCallback(
    (input: Omit<SectionBookmark, 'id' | 'createdAt'>) => {
      const id = `${input.projectId}::${input.sectionSlug}`;
      setBookmarks((prev) => {
        const exists = prev.some((b) => b.id === id);
        const next = exists
          ? prev.filter((b) => b.id !== id)
          : [{ ...input, id, createdAt: new Date().toISOString() }, ...prev];
        void saveSectionBookmarks(next);
        return next;
      });
    },
    []
  );

  const removeBookmark = useCallback((bookmarkId: string) => {
    setBookmarks((prev) => {
      const next = prev.filter((b) => b.id !== bookmarkId);
      void saveSectionBookmarks(next);
      return next;
    });
  }, []);

  const setReaderTheme = useCallback((theme: ReaderThemeKey) => {
    setPreferences((prev) => {
      const next = { ...prev, theme };
      void saveReaderPreferences(next);
      return next;
    });
  }, []);

  const adjustFontSize = useCallback((delta: number) => {
    setPreferences((prev) => {
      const fontSize = Math.max(15, Math.min(26, prev.fontSize + delta));
      const next = { ...prev, fontSize };
      void saveReaderPreferences(next);
      return next;
    });
  }, []);

  const value = useMemo<ShelfContextValue>(
    () => ({
      hydrated,
      savedIds,
      progressMap,
      bookmarks,
      preferences,
      isSaved,
      toggleSaved,
      updateProgress,
      isSectionBookmarked,
      toggleSectionBookmark,
      removeBookmark,
      setReaderTheme,
      adjustFontSize,
    }),
    [
      hydrated,
      savedIds,
      progressMap,
      bookmarks,
      preferences,
      isSaved,
      toggleSaved,
      updateProgress,
      isSectionBookmarked,
      toggleSectionBookmark,
      removeBookmark,
      setReaderTheme,
      adjustFontSize,
    ]
  );

  return <ShelfContext.Provider value={value}>{children}</ShelfContext.Provider>;
}

export function useShelf(): ShelfContextValue {
  const ctx = useContext(ShelfContext);
  if (!ctx) {
    throw new Error('useShelf must be used within a ShelfProvider.');
  }
  return ctx;
}
