import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  ActivityIndicator,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
  useWindowDimensions,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { BrandHeader } from '@/components/BrandHeader';
import { FilterChips } from '@/components/FilterChips';
import { ProjectCard } from '@/components/ProjectCard';
import { ReadingProgressBar } from '@/components/ReadingProgressBar';
import { COLORS, FONTS } from '@/constants/theme';
import { useShelf } from '@/hooks/useShelf';
import { fetchCategories, fetchProjects } from '@/services/api';
import { CategorySummary, ProjectSummary } from '@/types/project';

export default function HomeScreen() {
  const router = useRouter();
  const { width } = useWindowDimensions();
  const { progressMap, isSaved } = useShelf();

  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [techs, setTechs] = useState<CategorySummary[]>([]);
  const [searchText, setSearchText] = useState('');
  const [selectedTech, setSelectedTech] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    try {
      setError(null);
      const [projRes, catRes] = await Promise.all([
        fetchProjects(),
        fetchCategories(),
      ]);
      setProjects(projRes.items);
      setTechs(catRes.filter((c) => c.kind === 'technology').slice(0, 12));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to reach HackShelf API.');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const onRefresh = useCallback(() => {
    setRefreshing(true);
    void loadData();
  }, [loadData]);

  const featured = useMemo(() => projects.filter((p) => p.featured), [projects]);

  const filteredGrid = useMemo(() => {
    if (!selectedTech) return projects;
    const t = selectedTech.toLowerCase();
    return projects.filter((p) => p.technologies.some((x) => x.toLowerCase().includes(t)));
  }, [projects, selectedTech]);

  const continueReading = useMemo(() => {
    const entries = Object.values(progressMap).sort((a, b) =>
      b.updatedAt.localeCompare(a.updatedAt)
    );
    return entries[0] ?? null;
  }, [progressMap]);

  const handleSearchSubmit = () => {
    const q = searchText.trim();
    if (!q) return;
    router.push({ pathname: '/(tabs)/explore', params: { search: q } });
  };

  const isWide = width >= 900;

  return (
    <SafeAreaView style={styles.safe} edges={['top']}>
      <ScrollView
        contentContainerStyle={[styles.content, isWide && styles.contentWide]}
        showsVerticalScrollIndicator={false}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={COLORS.forest} />
        }
      >
        {/* Editorial Masthead */}
        <View style={styles.hero}>
          <BrandHeader
            count={projects.length}
            subtitle="A quiet digital library of winning hackathon projects — distilled into verified, developer-focused technical case studies."
          />

          {/* Search bar */}
          <View style={styles.searchBar}>
            <Ionicons name="search-outline" size={18} color={COLORS.inkSubtle} />
            <TextInput
              style={styles.searchInput}
              placeholder="Search projects, architectures, or technologies…"
              placeholderTextColor={COLORS.inkSubtle}
              value={searchText}
              onChangeText={setSearchText}
              onSubmitEditing={handleSearchSubmit}
              returnKeyType="search"
            />
            {searchText.trim().length > 0 ? (
              <TouchableOpacity onPress={handleSearchSubmit} style={styles.searchBtn}>
                <Text style={styles.searchBtnText}>Explore</Text>
              </TouchableOpacity>
            ) : null}
          </View>
        </View>

        {loading ? (
          <View style={styles.centerState}>
            <ActivityIndicator size="large" color={COLORS.forest} />
            <Text style={styles.stateText}>Opening the shelves…</Text>
          </View>
        ) : error ? (
          <View style={styles.errorBox}>
            <Ionicons name="cloud-offline-outline" size={24} color={COLORS.danger} />
            <Text style={styles.errorTitle}>Backend not reachable</Text>
            <Text style={styles.errorText}>
              {error} — make sure the FastAPI server is running on port 8000.
            </Text>
            <TouchableOpacity style={styles.retryBtn} onPress={loadData}>
              <Text style={styles.retryText}>Retry</Text>
            </TouchableOpacity>
          </View>
        ) : (
          <>
            {/* Continue Reading */}
            {continueReading ? (
              <View style={styles.section}>
                <Text style={styles.sectionEyebrow}>CONTINUE READING</Text>
                <TouchableOpacity
                  activeOpacity={0.86}
                  style={styles.continueCard}
                  onPress={() =>
                    router.push({
                      pathname: '/reader/[id]',
                      params: {
                        id: continueReading.projectId,
                        section: String(continueReading.sectionIndex),
                      },
                    })
                  }
                >
                  <View style={styles.continueLeft}>
                    <Text style={styles.continueMeta}>
                      {continueReading.hackathonName} · {continueReading.year} ·{' '}
                      {continueReading.percent}% complete
                    </Text>
                    <Text style={styles.continueTitle}>{continueReading.title}</Text>
                    <Text numberOfLines={1} style={styles.continueSection}>
                      Section {continueReading.sectionIndex + 1} of {continueReading.totalSections}:{' '}
                      {continueReading.sectionTitle}
                    </Text>
                    <View style={{ marginTop: 10, maxWidth: 360 }}>
                      <ReadingProgressBar percent={continueReading.percent} height={4} />
                    </View>
                  </View>
                  <View style={styles.resumePill}>
                    <Text style={styles.resumePillText}>Resume</Text>
                    <Ionicons name="arrow-forward" size={14} color={COLORS.ivory} />
                  </View>
                </TouchableOpacity>
              </View>
            ) : null}

            {/* Featured Winning Projects */}
            {featured.length > 0 ? (
              <View style={styles.section}>
                <View style={styles.sectionHeader}>
                  <View>
                    <Text style={styles.sectionEyebrow}>CURATED SHELF</Text>
                    <Text style={styles.sectionTitle}>Featured Winning Projects</Text>
                  </View>
                  <TouchableOpacity onPress={() => router.push('/(tabs)/explore')}>
                    <Text style={styles.linkText}>View all →</Text>
                  </TouchableOpacity>
                </View>

                <ScrollView
                  horizontal
                  showsHorizontalScrollIndicator={false}
                  contentContainerStyle={styles.horizontalRow}
                >
                  {featured.map((project) => (
                    <ProjectCard
                      key={project.id}
                      project={project}
                      saved={isSaved(project.id)}
                      progressPercent={progressMap[project.id]?.percent}
                      onPress={() => router.push(`/project/${project.id}`)}
                    />
                  ))}
                </ScrollView>
              </View>
            ) : null}

            {/* Browse by Technology */}
            {techs.length > 0 ? (
              <View style={styles.section}>
                <FilterChips
                  title="Browse by Technology"
                  options={techs.map((t) => ({
                    label: t.name,
                    value: t.name,
                    count: t.count,
                  }))}
                  selected={selectedTech}
                  onSelect={setSelectedTech}
                />
              </View>
            ) : null}

            {/* Recently Added / Project Cover Grid */}
            <View style={styles.section}>
              <View style={styles.sectionHeader}>
                <View>
                  <Text style={styles.sectionEyebrow}>
                    {selectedTech ? `FILTERED · ${selectedTech.toUpperCase()}` : 'RECENTLY ADDED'}
                  </Text>
                  <Text style={styles.sectionTitle}>The Reading Collection</Text>
                </View>
                <Text style={styles.countMeta}>{filteredGrid.length} shown</Text>
              </View>

              <View style={styles.grid}>
                {filteredGrid.map((project) => (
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
            </View>
          </>
        )}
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
    gap: 30,
  },
  contentWide: {
    paddingHorizontal: 40,
    maxWidth: 1180,
    width: '100%',
    alignSelf: 'center',
  },
  hero: {
    gap: 18,
    paddingBottom: 6,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  searchBar: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    backgroundColor: COLORS.surfaceElevated,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: 12,
    paddingHorizontal: 14,
    paddingVertical: 10,
    marginBottom: 14,
  },
  searchInput: {
    flex: 1,
    fontFamily: FONTS.sans,
    fontSize: 14.5,
    color: COLORS.charcoal,
    paddingVertical: 0,
  },
  searchBtn: {
    backgroundColor: COLORS.forest,
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
  },
  searchBtnText: {
    fontFamily: FONTS.sans,
    fontSize: 12,
    fontWeight: '600',
    color: COLORS.ivory,
  },
  centerState: {
    paddingVertical: 80,
    alignItems: 'center',
    gap: 12,
  },
  stateText: {
    fontFamily: FONTS.serif,
    fontSize: 16,
    color: COLORS.inkMuted,
  },
  errorBox: {
    backgroundColor: COLORS.surfaceElevated,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: 14,
    padding: 24,
    alignItems: 'center',
    gap: 10,
  },
  errorTitle: {
    fontFamily: FONTS.serif,
    fontSize: 19,
    fontWeight: '700',
    color: COLORS.charcoal,
  },
  errorText: {
    fontFamily: FONTS.sans,
    fontSize: 13.5,
    color: COLORS.inkMuted,
    textAlign: 'center',
    maxWidth: 420,
    lineHeight: 20,
  },
  retryBtn: {
    marginTop: 6,
    backgroundColor: COLORS.forest,
    paddingHorizontal: 18,
    paddingVertical: 9,
    borderRadius: 8,
  },
  retryText: {
    fontFamily: FONTS.sans,
    fontSize: 13,
    fontWeight: '600',
    color: COLORS.ivory,
  },
  section: {
    gap: 14,
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-end',
    gap: 12,
  },
  sectionEyebrow: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    letterSpacing: 1.1,
    color: COLORS.forest,
    fontWeight: '700',
    marginBottom: 2,
  },
  sectionTitle: {
    fontFamily: FONTS.serif,
    fontSize: 22,
    fontWeight: '700',
    color: COLORS.charcoal,
    letterSpacing: -0.3,
  },
  linkText: {
    fontFamily: FONTS.sans,
    fontSize: 13,
    color: COLORS.forest,
    fontWeight: '600',
  },
  countMeta: {
    fontFamily: FONTS.mono,
    fontSize: 11.5,
    color: COLORS.inkSubtle,
  },
  continueCard: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 16,
    flexWrap: 'wrap',
    backgroundColor: COLORS.surface,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: 14,
    padding: 18,
  },
  continueLeft: {
    flex: 1,
    minWidth: 220,
    gap: 4,
  },
  continueMeta: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    color: COLORS.forest,
    fontWeight: '600',
  },
  continueTitle: {
    fontFamily: FONTS.serif,
    fontSize: 21,
    fontWeight: '700',
    color: COLORS.charcoal,
  },
  continueSection: {
    fontFamily: FONTS.sans,
    fontSize: 13,
    color: COLORS.inkMuted,
  },
  resumePill: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: COLORS.forest,
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 999,
  },
  resumePillText: {
    fontFamily: FONTS.sans,
    fontSize: 13,
    fontWeight: '600',
    color: COLORS.ivory,
  },
  horizontalRow: {
    gap: 18,
    paddingBottom: 6,
    paddingRight: 16,
  },
  grid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 20,
  },
});
