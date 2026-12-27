import React, { useEffect, useState } from 'react';
import {
  ActivityIndicator,
  Linking,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
  useWindowDimensions,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { BookCover } from '@/components/BookCover';
import { ReadingProgressBar } from '@/components/ReadingProgressBar';
import { COLORS, FONTS } from '@/constants/theme';
import { useShelf } from '@/hooks/useShelf';
import { fetchProjectById } from '@/services/api';
import { ProjectRecord } from '@/types/project';

export default function ProjectDetailsScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const { width } = useWindowDimensions();
  const { isSaved, toggleSaved, progressMap } = useShelf();

  const [project, setProject] = useState<ProjectRecord | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    let active = true;
    setLoading(true);
    fetchProjectById(id)
      .then((data) => {
        if (active) setProject(data);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : 'Unable to load project.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [id]);

  const saved = project ? isSaved(project.id) : false;
  const progress = project ? progressMap[project.id] : undefined;
  const isWide = width >= 820;

  const openExternal = (url: string) => {
    void Linking.openURL(url);
  };

  return (
    <SafeAreaView style={styles.safe} edges={['top']}>
      <View style={styles.topBar}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backBtn}>
          <Ionicons name="arrow-back" size={18} color={COLORS.charcoal} />
          <Text style={styles.backText}>Back</Text>
        </TouchableOpacity>
        {project ? (
          <TouchableOpacity
            onPress={() => toggleSaved(project.id)}
            style={[styles.saveChip, saved && styles.saveChipActive]}
          >
            <Ionicons
              name={saved ? 'bookmark' : 'bookmark-outline'}
              size={15}
              color={saved ? COLORS.ivory : COLORS.forest}
            />
            <Text style={[styles.saveChipText, saved && styles.saveChipTextActive]}>
              {saved ? 'Saved' : 'Save Project'}
            </Text>
          </TouchableOpacity>
        ) : null}
      </View>

      {loading ? (
        <View style={styles.center}>
          <ActivityIndicator size="large" color={COLORS.forest} />
        </View>
      ) : error || !project ? (
        <View style={styles.center}>
          <Text style={styles.errTitle}>Project unavailable</Text>
          <Text style={styles.errSub}>{error || 'Not found.'}</Text>
        </View>
      ) : (
        <ScrollView contentContainerStyle={[styles.content, isWide && styles.contentWide]}>
          <View style={[styles.hero, isWide && styles.heroWide]}>
            <View style={styles.coverCol}>
              <BookCover
                title={project.title}
                hackathonName={project.hackathon_name}
                year={project.year}
                award={project.award}
                category={project.category}
                technologies={project.technologies}
                size="lg"
              />
            </View>

            <View style={styles.infoCol}>
              <View style={styles.badgeRow}>
                <View style={styles.awardBadge}>
                  <Text style={styles.awardBadgeText}>★ {project.award}</Text>
                </View>
                <View style={styles.verifiedBadge}>
                  <Ionicons name="checkmark-circle" size={13} color={COLORS.forest} />
                  <Text style={styles.verifiedText}>
                    Verified · {project.verification_score}/100
                  </Text>
                </View>
              </View>

              <Text style={styles.title}>{project.title}</Text>
              <Text style={styles.hackathonMeta}>
                {project.hackathon_name} ({project.year}) · {project.category} ·{' '}
                {project.reading_time_minutes} min read
              </Text>

              {project.subtitle ? <Text style={styles.subtitle}>{project.subtitle}</Text> : null}
              <Text style={styles.overview}>{project.short_description}</Text>

              {progress ? (
                <View style={styles.progressBox}>
                  <View style={styles.progressLabelRow}>
                    <Text style={styles.progressLabel}>
                      Reading progress: {progress.percent}%
                    </Text>
                    <Text style={styles.progressSection}>
                      Section {progress.sectionIndex + 1} of {progress.totalSections}
                    </Text>
                  </View>
                  <ReadingProgressBar percent={progress.percent} height={4} />
                </View>
              ) : null}

              {/* Primary CTA buttons */}
              <View style={styles.ctaRow}>
                <TouchableOpacity
                  style={styles.readBtn}
                  onPress={() =>
                    router.push({
                      pathname: '/reader/[id]',
                      params: {
                        id: project.id,
                        section: String(progress?.sectionIndex ?? 0),
                      },
                    })
                  }
                >
                  <Ionicons name="book-outline" size={17} color={COLORS.ivory} />
                  <Text style={styles.readBtnText}>
                    {progress ? 'Resume Reading' : 'Read Project'}
                  </Text>
                </TouchableOpacity>

                <TouchableOpacity
                  style={styles.secondaryBtn}
                  onPress={() => openExternal(project.original_url)}
                >
                  <Ionicons name="open-outline" size={16} color={COLORS.forest} />
                  <Text style={styles.secondaryBtnText}>Original Source</Text>
                </TouchableOpacity>

                {project.github_url ? (
                  <TouchableOpacity
                    style={styles.secondaryBtn}
                    onPress={() => openExternal(project.github_url!)}
                  >
                    <Ionicons name="logo-github" size={16} color={COLORS.forest} />
                    <Text style={styles.secondaryBtnText}>GitHub</Text>
                  </TouchableOpacity>
                ) : null}

                {project.demo_url ? (
                  <TouchableOpacity
                    style={styles.secondaryBtn}
                    onPress={() => openExternal(project.demo_url!)}
                  >
                    <Ionicons name="globe-outline" size={16} color={COLORS.forest} />
                    <Text style={styles.secondaryBtnText}>Demo</Text>
                  </TouchableOpacity>
                ) : null}
              </View>
            </View>
          </View>

          {/* Technology Stack */}
          <View style={styles.block}>
            <Text style={styles.blockTitle}>Technologies Documented</Text>
            <View style={styles.tagWrap}>
              {project.technologies.map((tech) => (
                <TouchableOpacity
                  key={tech}
                  style={styles.tag}
                  onPress={() =>
                    router.push({
                      pathname: '/(tabs)/explore',
                      params: { technology: tech },
                    })
                  }
                >
                  <Text style={styles.tagText}>{tech}</Text>
                </TouchableOpacity>
              ))}
            </View>
          </View>

          {/* Table of Contents */}
          <View style={styles.block}>
            <Text style={styles.blockTitle}>
              Table of Contents ({project.content_sections.length} sections)
            </Text>
            <View style={styles.tocList}>
              {project.content_sections.map((section, idx) => (
                <TouchableOpacity
                  key={section.slug}
                  style={styles.tocRow}
                  onPress={() =>
                    router.push({
                      pathname: '/reader/[id]',
                      params: { id: project.id, section: String(idx) },
                    })
                  }
                >
                  <Text style={styles.tocNum}>{String(idx + 1).padStart(2, '0')}</Text>
                  <View style={styles.tocCenter}>
                    <Text style={styles.tocTitle}>{section.title}</Text>
                    <Text style={styles.tocLabel}>
                      {section.fact_label === 'documented'
                        ? 'Documented fact'
                        : section.fact_label === 'observation'
                        ? 'Technical observation'
                        : 'Documented + observation'}
                    </Text>
                  </View>
                  <Ionicons name="chevron-forward" size={16} color={COLORS.inkSubtle} />
                </TouchableOpacity>
              ))}
            </View>
          </View>

          {/* Source Attribution */}
          <View style={styles.attribution}>
            <Text style={styles.attrTitle}>Source Attribution & Verification</Text>
            <Text style={styles.attrBody}>
              Source: {project.source.source_name}.{' '}
              {project.source.license_note || 'Original public announcement preserved.'}
            </Text>
            <Text style={styles.attrMeta}>
              Pipeline mode:{' '}
              {project.processing_mode === 'groq_llm'
                ? 'LangGraph + Groq LLM (3 agents)'
                : 'LangGraph deterministic grounded mode (set GROQ_API_KEY for LLM synthesis)'}
            </Text>
          </View>
        </ScrollView>
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: {
    flex: 1,
    backgroundColor: COLORS.ivory,
  },
  topBar: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  backBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingVertical: 4,
    paddingRight: 10,
  },
  backText: {
    fontFamily: FONTS.sans,
    fontSize: 14,
    fontWeight: '600',
    color: COLORS.charcoal,
  },
  saveChip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: 13,
    paddingVertical: 7,
    borderRadius: 999,
    borderWidth: 1,
    borderColor: COLORS.forest,
    backgroundColor: 'transparent',
  },
  saveChipActive: {
    backgroundColor: COLORS.forest,
  },
  saveChipText: {
    fontFamily: FONTS.sans,
    fontSize: 12.5,
    fontWeight: '600',
    color: COLORS.forest,
  },
  saveChipTextActive: {
    color: COLORS.ivory,
  },
  center: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    padding: 24,
  },
  errTitle: {
    fontFamily: FONTS.serif,
    fontSize: 20,
    fontWeight: '700',
    color: COLORS.charcoal,
  },
  errSub: {
    fontFamily: FONTS.sans,
    fontSize: 13.5,
    color: COLORS.inkMuted,
  },
  content: {
    paddingHorizontal: 20,
    paddingTop: 24,
    paddingBottom: 56,
    gap: 28,
  },
  contentWide: {
    paddingHorizontal: 40,
    maxWidth: 1040,
    width: '100%',
    alignSelf: 'center',
  },
  hero: {
    gap: 24,
    alignItems: 'center',
  },
  heroWide: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 36,
  },
  coverCol: {
    alignItems: 'center',
  },
  infoCol: {
    flex: 1,
    gap: 12,
    width: '100%',
  },
  badgeRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  awardBadge: {
    backgroundColor: COLORS.goldSoft,
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 999,
  },
  awardBadgeText: {
    fontFamily: FONTS.sans,
    fontSize: 11.5,
    fontWeight: '700',
    color: COLORS.gold,
  },
  verifiedBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    backgroundColor: COLORS.forestSoft,
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 999,
  },
  verifiedText: {
    fontFamily: FONTS.mono,
    fontSize: 11,
    color: COLORS.forest,
    fontWeight: '600',
  },
  title: {
    fontFamily: FONTS.serif,
    fontSize: 34,
    fontWeight: '700',
    color: COLORS.charcoal,
    letterSpacing: -0.6,
  },
  hackathonMeta: {
    fontFamily: FONTS.mono,
    fontSize: 12,
    color: COLORS.inkMuted,
  },
  subtitle: {
    fontFamily: FONTS.serif,
    fontSize: 17,
    fontStyle: 'italic',
    color: COLORS.forest,
    lineHeight: 24,
  },
  overview: {
    fontFamily: FONTS.sans,
    fontSize: 15,
    color: COLORS.charcoal,
    lineHeight: 24,
  },
  progressBox: {
    backgroundColor: COLORS.surface,
    borderRadius: 10,
    padding: 12,
    gap: 8,
    borderWidth: 1,
    borderColor: COLORS.border,
  },
  progressLabelRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  progressLabel: {
    fontFamily: FONTS.mono,
    fontSize: 11,
    color: COLORS.forest,
    fontWeight: '700',
  },
  progressSection: {
    fontFamily: FONTS.mono,
    fontSize: 11,
    color: COLORS.inkSubtle,
  },
  ctaRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 10,
    marginTop: 6,
  },
  readBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: COLORS.forest,
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 10,
  },
  readBtnText: {
    fontFamily: FONTS.sans,
    fontSize: 14,
    fontWeight: '700',
    color: COLORS.ivory,
  },
  secondaryBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    borderWidth: 1,
    borderColor: COLORS.borderStrong,
    backgroundColor: COLORS.surfaceElevated,
    paddingHorizontal: 14,
    paddingVertical: 11,
    borderRadius: 10,
  },
  secondaryBtnText: {
    fontFamily: FONTS.sans,
    fontSize: 13,
    fontWeight: '600',
    color: COLORS.forest,
  },
  block: {
    gap: 12,
  },
  blockTitle: {
    fontFamily: FONTS.serif,
    fontSize: 21,
    fontWeight: '700',
    color: COLORS.charcoal,
  },
  tagWrap: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  tag: {
    backgroundColor: COLORS.surface,
    borderWidth: 1,
    borderColor: COLORS.border,
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 999,
  },
  tagText: {
    fontFamily: FONTS.mono,
    fontSize: 12,
    color: COLORS.charcoal,
  },
  tocList: {
    backgroundColor: COLORS.surfaceElevated,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderRadius: 14,
    overflow: 'hidden',
  },
  tocRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 14,
    paddingHorizontal: 18,
    paddingVertical: 14,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  tocNum: {
    fontFamily: FONTS.mono,
    fontSize: 12,
    color: COLORS.forest,
    fontWeight: '700',
    width: 24,
  },
  tocCenter: {
    flex: 1,
    gap: 2,
  },
  tocTitle: {
    fontFamily: FONTS.serif,
    fontSize: 16,
    fontWeight: '600',
    color: COLORS.charcoal,
  },
  tocLabel: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    color: COLORS.inkSubtle,
  },
  attribution: {
    backgroundColor: COLORS.surface,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: COLORS.border,
    padding: 18,
    gap: 6,
  },
  attrTitle: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    letterSpacing: 0.9,
    textTransform: 'uppercase',
    color: COLORS.forest,
    fontWeight: '700',
  },
  attrBody: {
    fontFamily: FONTS.sans,
    fontSize: 13,
    color: COLORS.inkMuted,
    lineHeight: 20,
  },
  attrMeta: {
    fontFamily: FONTS.mono,
    fontSize: 11,
    color: COLORS.inkSubtle,
  },
});
