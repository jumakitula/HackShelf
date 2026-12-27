import React, { useEffect, useMemo, useState } from 'react';
import {
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
  useWindowDimensions,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { ProjectCard } from '@/components/ProjectCard';
import { ReadingProgressBar } from '@/components/ReadingProgressBar';
import { COLORS, FONTS } from '@/constants/theme';
import { useShelf } from '@/hooks/useShelf';
import { fetchProjects } from '@/services/api';
import { ProjectSummary } from '@/types/project';

export default function ShelfScreen() {
  const router = useRouter();
  const { width } = useWindowDimensions();
  const { savedIds, progressMap, bookmarks, removeBookmark, isSaved } = useShelf();
  const [allProjects, setAllProjects] = useState<ProjectSummary[]>([]);

  useEffect(() => {
    fetchProjects()
      .then((res) => setAllProjects(res.items))
      .catch(() => {});
  }, []);

  const savedProjects = useMemo(
    () =>
      savedIds
        .map((id) => allProjects.find((p) => p.id === id))
        .filter((p): p is ProjectSummary => Boolean(p)),
    [savedIds, allProjects]
  );

  const recentlyRead = useMemo(
    () =>
      Object.values(progressMap).sort((a, b) => b.updatedAt.localeCompare(a.updatedAt)),
    [progressMap]
  );

  const isWide = width >= 900;

  return (
    <SafeAreaView style={styles.safe} edges={['top']}>
      <ScrollView
        contentContainerStyle={[styles.content, isWide && styles.contentWide]}
        showsVerticalScrollIndicator={false}
      >
        <View style={styles.header}>
          <Text style={styles.eyebrow}>LOCAL LIBRARY</Text>
          <Text style={styles.title}>My Shelf</Text>
          <Text style={styles.subtitle}>
            Saved projects, reading progress, and bookmarked sections — stored privately on this device.
          </Text>
        </View>

        {/* Saved Projects */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Saved Projects ({savedProjects.length})</Text>
          {savedProjects.length === 0 ? (
            <View style={styles.emptyCard}>
              <Ionicons name="bookmark-outline" size={22} color={COLORS.inkSubtle} />
              <Text style={styles.emptyText}>
                Save any winning project from its details page to keep it here for offline reference.
              </Text>
            </View>
          ) : (
            <View style={styles.grid}>
              {savedProjects.map((project) => (
                <ProjectCard
                  key={project.id}
                  project={project}
                  compact={!isWide}
                  saved={isSaved(project.id)}
                  progressPercent={progressMap[project.id]?.percent}
                  onPress={() => router.push(`/project/${project.id}`)}
                />
              ))}
            </View>
          )}
        </View>

        {/* Recently Read & Progress */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Reading Progress ({recentlyRead.length})</Text>
          {recentlyRead.length === 0 ? (
            <View style={styles.emptyCard}>
              <Ionicons name="book-outline" size={22} color={COLORS.inkSubtle} />
              <Text style={styles.emptyText}>
                Open any technical case study in the Reader and your progress will be saved automatically.
              </Text>
            </View>
          ) : (
            <View style={styles.list}>
              {recentlyRead.map((entry) => (
                <TouchableOpacity
                  key={entry.projectId}
                  style={styles.rowCard}
                  onPress={() =>
                    router.push({
                      pathname: '/reader/[id]',
                      params: {
                        id: entry.projectId,
                        section: String(entry.sectionIndex),
                      },
                    })
                  }
                >
                  <View style={styles.rowLeft}>
                    <Text style={styles.rowTitle}>{entry.title}</Text>
                    <Text style={styles.rowSub}>
                      Section {entry.sectionIndex + 1}/{entry.totalSections} · {entry.sectionTitle}
                    </Text>
                    <View style={{ marginTop: 8 }}>
                      <ReadingProgressBar percent={entry.percent} height={3} />
                    </View>
                  </View>
                  <View style={styles.rowRight}>
                    <Text style={styles.percentText}>{entry.percent}%</Text>
                    <Text style={styles.resumeLink}>Resume →</Text>
                  </View>
                </TouchableOpacity>
              ))}
            </View>
          )}
        </View>

        {/* Bookmarked Sections */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Bookmarked Sections ({bookmarks.length})</Text>
          {bookmarks.length === 0 ? (
            <View style={styles.emptyCard}>
              <Ionicons name="ribbon-outline" size={22} color={COLORS.inkSubtle} />
              <Text style={styles.emptyText}>
                Tap the bookmark icon inside the Reader to save specific architecture or takeaway sections.
              </Text>
            </View>
          ) : (
            <View style={styles.list}>
              {bookmarks.map((bm) => (
                <View key={bm.id} style={styles.rowCard}>
                  <TouchableOpacity
                    style={styles.rowLeft}
                    onPress={() =>
                      router.push({
                        pathname: '/reader/[id]',
                        params: {
                          id: bm.projectId,
                          section: String(bm.sectionIndex),
                        },
                      })
                    }
                  >
                    <Text style={styles.bmProject}>{bm.projectTitle}</Text>
                    <Text style={styles.rowTitle}>{bm.sectionTitle}</Text>
                  </TouchableOpacity>
                  <TouchableOpacity
                    onPress={() => removeBookmark(bm.id)}
                    style={styles.removeBtn}
                    accessibilityLabel="Remove bookmark"
                  >
                    <Ionicons name="trash-outline" size={17} color={COLORS.inkSubtle} />
                  </TouchableOpacity>
                </View>
              ))}
            </View>
          )}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: {
    flex: 1,
    backgroundColor: COLORS.ivory,
  },
  content: {
    paddingHorizontal: 20,
    paddingTop: 18,
    paddingBottom: 44,
    gap: 28,
  },
  contentWide: {
    paddingHorizontal: 40,
    maxWidth: 1180,
    width: '100%',
    alignSelf: 'center',
  },
  header: {
    gap: 6,
    paddingBottom: 14,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  eyebrow: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    letterSpacing: 1.1,
    color: COLORS.forest,
    fontWeight: '700',
  },
  title: {
    fontFamily: FONTS.serif,
    fontSize: 28,
    fontWeight: '700',
    color: COLORS.charcoal,
  },
  subtitle: {
    fontFamily: FONTS.sans,
    fontSize: 14,
    color: COLORS.inkMuted,
    lineHeight: 20,
  },
  section: {
    gap: 12,
  },
  sectionTitle: {
    fontFamily: FONTS.serif,
    fontSize: 20,
    fontWeight: '700',
    color: COLORS.charcoal,
  },
  emptyCard: {
    backgroundColor: COLORS.surface,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: 12,
    padding: 20,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  emptyText: {
    flex: 1,
    fontFamily: FONTS.sans,
    fontSize: 13.5,
    color: COLORS.inkMuted,
    lineHeight: 20,
  },
  grid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 20,
  },
  list: {
    gap: 10,
  },
  rowCard: {
    backgroundColor: COLORS.surfaceElevated,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 14,
  },
  rowLeft: {
    flex: 1,
    gap: 3,
  },
  rowRight: {
    alignItems: 'flex-end',
    gap: 4,
  },
  rowTitle: {
    fontFamily: FONTS.serif,
    fontSize: 16.5,
    fontWeight: '700',
    color: COLORS.charcoal,
  },
  rowSub: {
    fontFamily: FONTS.sans,
    fontSize: 12.5,
    color: COLORS.inkMuted,
  },
  percentText: {
    fontFamily: FONTS.mono,
    fontSize: 13,
    fontWeight: '700',
    color: COLORS.forest,
  },
  resumeLink: {
    fontFamily: FONTS.sans,
    fontSize: 12,
    color: COLORS.forest,
    fontWeight: '600',
  },
  bmProject: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    color: COLORS.forest,
    textTransform: 'uppercase',
    letterSpacing: 0.7,
  },
  removeBtn: {
    padding: 8,
  },
});
