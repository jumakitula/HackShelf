import React, { useCallback, useEffect, useState } from 'react';
import {
  ActivityIndicator,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
  useWindowDimensions,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { FilterChips } from '@/components/FilterChips';
import { ProjectCard } from '@/components/ProjectCard';
import { COLORS, FONTS } from '@/constants/theme';
import { useShelf } from '@/hooks/useShelf';
import { fetchCategories, fetchHackathons, fetchProjects } from '@/services/api';
import { CategorySummary, HackathonSummary, ProjectSummary } from '@/types/project';

export default function ExploreScreen() {
  const router = useRouter();
  const params = useLocalSearchParams<{ search?: string; technology?: string }>();
  const { width } = useWindowDimensions();
  const { isSaved, progressMap } = useShelf();

  const [search, setSearch] = useState(params.search || '');
  const [selectedHackathon, setSelectedHackathon] = useState<string | null>(null);
  const [selectedYear, setSelectedYear] = useState<string | null>(null);
  const [selectedTech, setSelectedTech] = useState<string | null>(params.technology || null);
  const [selectedAward, setSelectedAward] = useState<string | null>(null);

  const [items, setItems] = useState<ProjectSummary[]>([]);
  const [years, setYears] = useState<number[]>([]);
  const [awards, setAwards] = useState<string[]>([]);
  const [hackathons, setHackathons] = useState<HackathonSummary[]>([]);
  const [techs, setTechs] = useState<CategorySummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (params.search && params.search !== search) {
      setSearch(params.search);
    }
    if (params.technology) {
      setSelectedTech(params.technology);
    }
  }, [params.search, params.technology]);

  useEffect(() => {
    let active = true;
    Promise.all([fetchHackathons(), fetchCategories()])
      .then(([h, c]) => {
        if (!active) return;
        setHackathons(h);
        setTechs(c.filter((item) => item.kind === 'technology').slice(0, 14));
      })
      .catch(() => {
        // Handled cleanly by primary query state
      });
    return () => {
      active = false;
    };
  }, []);

  const runQuery = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await fetchProjects({
        search: search.trim() || undefined,
        hackathon: selectedHackathon || undefined,
        year: selectedYear ? Number(selectedYear) : null,
        technology: selectedTech || undefined,
        award: selectedAward || undefined,
      });
      setItems(res.items);
      setYears(res.available_years);
      setAwards(res.available_awards);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load catalog.');
    } finally {
      setLoading(false);
    }
  }, [search, selectedHackathon, selectedYear, selectedTech, selectedAward]);

  useEffect(() => {
    const timer = setTimeout(() => {
      void runQuery();
    }, 180);
    return () => clearTimeout(timer);
  }, [runQuery]);

  const hasFilters = Boolean(
    search.trim() || selectedHackathon || selectedYear || selectedTech || selectedAward
  );

  const clearFilters = () => {
    setSearch('');
    setSelectedHackathon(null);
    setSelectedYear(null);
    setSelectedTech(null);
    setSelectedAward(null);
  };

  const isWide = width >= 900;

  return (
    <SafeAreaView style={styles.safe} edges={['top']}>
      <ScrollView
        contentContainerStyle={[styles.content, isWide && styles.contentWide]}
        showsVerticalScrollIndicator={false}
      >
        <View style={styles.header}>
          <Text style={styles.eyebrow}>CATALOG</Text>
          <View style={styles.titleRow}>
            <Text style={styles.title}>Explore Winning Projects</Text>
            {hasFilters ? (
              <TouchableOpacity onPress={clearFilters} style={styles.clearBtn}>
                <Text style={styles.clearBtnText}>Clear all</Text>
              </TouchableOpacity>
            ) : null}
          </View>

          <View style={styles.searchBar}>
            <Ionicons name="search-outline" size={18} color={COLORS.inkSubtle} />
            <TextInput
              style={styles.searchInput}
              placeholder="Search by title, stack, hackathon, or award…"
              placeholderTextColor={COLORS.inkSubtle}
              value={search}
              onChangeText={setSearch}
              returnKeyType="search"
            />
            {search.length > 0 ? (
              <TouchableOpacity onPress={() => setSearch('')}>
                <Ionicons name="close-circle" size={18} color={COLORS.inkSubtle} />
              </TouchableOpacity>
            ) : null}
          </View>
        </View>

        <View style={styles.filters}>
          <FilterChips
            title="Year"
            options={years.map((y) => ({ label: String(y), value: String(y) }))}
            selected={selectedYear}
            onSelect={setSelectedYear}
          />
          <FilterChips
            title="Hackathon"
            options={hackathons.map((h) => ({
              label: h.name,
              value: h.name,
              count: h.project_count,
            }))}
            selected={selectedHackathon}
            onSelect={setSelectedHackathon}
          />
          <FilterChips
            title="Technology"
            options={techs.map((t) => ({
              label: t.name,
              value: t.name,
            }))}
            selected={selectedTech}
            onSelect={setSelectedTech}
          />
          <FilterChips
            title="Award"
            options={awards.map((a) => ({ label: a, value: a }))}
            selected={selectedAward}
            onSelect={setSelectedAward}
          />
        </View>

        <View style={styles.resultsBar}>
          <Text style={styles.resultsText}>
            {loading ? 'Searching catalog…' : `${items.length} project${items.length === 1 ? '' : 's'} found`}
          </Text>
        </View>

        {loading ? (
          <View style={styles.center}>
            <ActivityIndicator size="large" color={COLORS.forest} />
          </View>
        ) : error ? (
          <View style={styles.emptyBox}>
            <Text style={styles.emptyTitle}>Could not load projects</Text>
            <Text style={styles.emptyText}>{error}</Text>
          </View>
        ) : items.length === 0 ? (
          <View style={styles.emptyBox}>
            <Ionicons name="book-outline" size={28} color={COLORS.inkSubtle} />
            <Text style={styles.emptyTitle}>No matching editions</Text>
            <Text style={styles.emptyText}>Try broadening your search or clearing one of the active filters.</Text>
            <TouchableOpacity onPress={clearFilters} style={styles.resetBtn}>
              <Text style={styles.resetBtnText}>Reset filters</Text>
            </TouchableOpacity>
          </View>
        ) : (
          <View style={styles.grid}>
            {items.map((project) => (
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
    gap: 20,
  },
  contentWide: {
    paddingHorizontal: 40,
    maxWidth: 1180,
    width: '100%',
    alignSelf: 'center',
  },
  header: {
    gap: 10,
  },
  eyebrow: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    letterSpacing: 1.1,
    color: COLORS.forest,
    fontWeight: '700',
  },
  titleRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    gap: 12,
    flexWrap: 'wrap',
  },
  title: {
    fontFamily: FONTS.serif,
    fontSize: 27,
    fontWeight: '700',
    color: COLORS.charcoal,
    letterSpacing: -0.4,
  },
  clearBtn: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 999,
    backgroundColor: COLORS.forestSoft,
  },
  clearBtnText: {
    fontFamily: FONTS.sans,
    fontSize: 12,
    fontWeight: '600',
    color: COLORS.forest,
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
  },
  searchInput: {
    flex: 1,
    fontFamily: FONTS.sans,
    fontSize: 14.5,
    color: COLORS.charcoal,
    paddingVertical: 0,
  },
  filters: {
    gap: 14,
    paddingBottom: 14,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  resultsBar: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  resultsText: {
    fontFamily: FONTS.mono,
    fontSize: 11.5,
    color: COLORS.inkSubtle,
  },
  center: {
    paddingVertical: 60,
    alignItems: 'center',
  },
  emptyBox: {
    padding: 36,
    alignItems: 'center',
    gap: 10,
    backgroundColor: COLORS.surface,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: COLORS.border,
  },
  emptyTitle: {
    fontFamily: FONTS.serif,
    fontSize: 19,
    fontWeight: '700',
    color: COLORS.charcoal,
  },
  emptyText: {
    fontFamily: FONTS.sans,
    fontSize: 13.5,
    color: COLORS.inkMuted,
    textAlign: 'center',
    maxWidth: 360,
  },
  resetBtn: {
    marginTop: 6,
    backgroundColor: COLORS.forest,
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 8,
  },
  resetBtnText: {
    fontFamily: FONTS.sans,
    fontSize: 13,
    fontWeight: '600',
    color: COLORS.ivory,
  },
  grid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 20,
  },
});
