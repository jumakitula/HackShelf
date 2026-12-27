import React, { useEffect, useRef, useState } from 'react';
import {
  ActivityIndicator,
  Linking,
  Modal,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { ReadingProgressBar } from '@/components/ReadingProgressBar';
import { FONTS, READER_THEMES } from '@/constants/theme';
import { useShelf } from '@/hooks/useShelf';
import { fetchProjectById } from '@/services/api';
import { ProjectRecord, ReaderThemeKey } from '@/types/project';

function renderFormattedText(text: string, color: string, accent: string, fontSize: number) {
  // Lightweight inline bold (**text**) + clickable URL rendering
  const parts = text.split(/(\*\*[^*]+\*\*|https?:\/\/[^\s)]+)/g);
  return (
    <Text
      style={{
        fontFamily: FONTS.serif,
        fontSize,
        lineHeight: Math.round(fontSize * 1.72),
        color,
      }}
    >
      {parts.map((part, idx) => {
        if (part.startsWith('**') && part.endsWith('**')) {
          return (
            <Text key={idx} style={{ fontWeight: '700' }}>
              {part.slice(2, -2)}
            </Text>
          );
        }
        if (part.startsWith('http://') || part.startsWith('https://')) {
          return (
            <Text
              key={idx}
              style={{ color: accent, textDecorationLine: 'underline' }}
              onPress={() => void Linking.openURL(part)}
            >
              {part}
            </Text>
          );
        }
        return <Text key={idx}>{part}</Text>;
      })}
    </Text>
  );
}

export default function ReaderScreen() {
  const { id, section: sectionParam } = useLocalSearchParams<{
    id: string;
    section?: string;
  }>();
  const router = useRouter();
  const scrollRef = useRef<ScrollView>(null);

  const {
    preferences,
    setReaderTheme,
    adjustFontSize,
    updateProgress,
    isSectionBookmarked,
    toggleSectionBookmark,
  } = useShelf();

  const [project, setProject] = useState<ProjectRecord | null>(null);
  const [sectionIdx, setSectionIdx] = useState(0);
  const [loading, setLoading] = useState(true);
  const [tocOpen, setTocOpen] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);

  const theme = READER_THEMES[preferences.theme];

  useEffect(() => {
    if (!id) return;
    let active = true;
    fetchProjectById(id)
      .then((data) => {
        if (!active) return;
        setProject(data);
        const requested = sectionParam ? Number(sectionParam) : 0;
        const clamped = Number.isFinite(requested)
          ? Math.max(0, Math.min(data.content_sections.length - 1, requested))
          : 0;
        setSectionIdx(clamped);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [id, sectionParam]);

  useEffect(() => {
    if (!project || !project.content_sections.length) return;
    const current = project.content_sections[sectionIdx];
    if (!current) return;
    updateProgress({
      projectId: project.id,
      title: project.title,
      hackathonName: project.hackathon_name,
      year: project.year,
      category: project.category,
      award: project.award,
      sectionIndex: sectionIdx,
      sectionTitle: current.title,
      totalSections: project.content_sections.length,
    });
    scrollRef.current?.scrollTo({ y: 0, animated: false });
  }, [project, sectionIdx, updateProgress]);

  if (loading) {
    return (
      <SafeAreaView style={[styles.safe, { backgroundColor: theme.bg }]}>
        <View style={styles.center}>
          <ActivityIndicator size="large" color={theme.accent} />
        </View>
      </SafeAreaView>
    );
  }

  if (!project || project.content_sections.length === 0) {
    return (
      <SafeAreaView style={[styles.safe, { backgroundColor: theme.bg }]}>
        <View style={styles.center}>
          <Text style={[styles.emptyTitle, { color: theme.text }]}>
            No readable content available
          </Text>
          <TouchableOpacity onPress={() => router.back()}>
            <Text style={{ color: theme.accent, fontFamily: FONTS.sans, fontWeight: '600' }}>
              ← Return to library
            </Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  const sections = project.content_sections;
  const current = sections[sectionIdx];
  const total = sections.length;
  const percent = Math.round(((sectionIdx + 1) / total) * 100);
  const bookmarked = isSectionBookmarked(project.id, current.slug);

  const factLabelText =
    current.fact_label === 'documented'
      ? 'DOCUMENTED FACT'
      : current.fact_label === 'observation'
      ? 'TECHNICAL OBSERVATION'
      : 'DOCUMENTED + OBSERVATION';

  return (
    <SafeAreaView style={[styles.safe, { backgroundColor: theme.bg }]} edges={['top', 'bottom']}>
      {/* Distraction-free Header */}
      <View style={[styles.topBar, { borderBottomColor: theme.border }]}>
        <TouchableOpacity
          onPress={() => router.back()}
          style={styles.iconBtn}
          accessibilityLabel="Close reader"
        >
          <Ionicons name="close" size={22} color={theme.text} />
        </TouchableOpacity>

        <View style={styles.topCenter}>
          <Text numberOfLines={1} style={[styles.topBookTitle, { color: theme.text }]}>
            {project.title}
          </Text>
          <Text style={[styles.topMeta, { color: theme.muted }]}>
            {sectionIdx + 1} / {total} · {percent}%
          </Text>
        </View>

        <View style={styles.topActions}>
          <TouchableOpacity
            onPress={() =>
              toggleSectionBookmark({
                projectId: project.id,
                projectTitle: project.title,
                sectionSlug: current.slug,
                sectionTitle: current.title,
                sectionIndex: sectionIdx,
              })
            }
            style={styles.iconBtn}
            accessibilityLabel="Bookmark section"
          >
            <Ionicons
              name={bookmarked ? 'bookmark' : 'bookmark-outline'}
              size={20}
              color={bookmarked ? theme.accent : theme.text}
            />
          </TouchableOpacity>

          <TouchableOpacity
            onPress={() => setTocOpen(true)}
            style={styles.iconBtn}
            accessibilityLabel="Open table of contents"
          >
            <Ionicons name="list-outline" size={22} color={theme.text} />
          </TouchableOpacity>

          <TouchableOpacity
            onPress={() => setSettingsOpen(true)}
            style={styles.iconBtn}
            accessibilityLabel="Reader display settings"
          >
            <Text style={[styles.aaBtn, { color: theme.text }]}>Aa</Text>
          </TouchableOpacity>
        </View>
      </View>

      <ReadingProgressBar
        percent={percent}
        height={2}
        trackColor={theme.border}
        fillColor={theme.accent}
      />

      {/* Reader Body */}
      <ScrollView
        ref={scrollRef}
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
      >
        <View style={styles.page}>
          <View style={styles.sectionMetaRow}>
            <Text style={[styles.chapterTag, { color: theme.accent }]}>
              SECTION {String(current.order).padStart(2, '0')}
            </Text>
            <View style={[styles.factPill, { backgroundColor: theme.accentSoft }]}>
              <Text style={[styles.factText, { color: theme.accent }]}>{factLabelText}</Text>
            </View>
          </View>

          <Text
            style={[
              styles.sectionHeading,
              { color: theme.text, fontSize: Math.min(36, preferences.fontSize + 10) },
            ]}
          >
            {current.title}
          </Text>

          <View style={[styles.ornament, { backgroundColor: theme.accent }]} />

          <View style={styles.proseBlock}>
            {current.content
              .split('\n\n')
              .filter(Boolean)
              .map((para, idx) => (
                <View key={idx}>
                  {renderFormattedText(para, theme.text, theme.accent, preferences.fontSize)}
                </View>
              ))}
          </View>

          {current.bullets.length > 0 ? (
            <View style={styles.bulletList}>
              {current.bullets.map((bullet, idx) => (
                <View key={idx} style={styles.bulletRow}>
                  <View style={[styles.bulletDot, { backgroundColor: theme.accent }]} />
                  <View style={{ flex: 1 }}>
                    {renderFormattedText(
                      bullet,
                      theme.text,
                      theme.accent,
                      Math.max(15, preferences.fontSize - 1)
                    )}
                  </View>
                </View>
              ))}
            </View>
          ) : null}

          <View style={[styles.footerDivider, { borderTopColor: theme.border }]}>
            <Text style={[styles.footerCaption, { color: theme.muted }]}>
              {project.hackathon_name} ({project.year}) · {project.award}
            </Text>
          </View>
        </View>
      </ScrollView>

      {/* Previous / Next Navigation Bar */}
      <View
        style={[
          styles.bottomBar,
          { backgroundColor: theme.surface, borderTopColor: theme.border },
        ]}
      >
        <TouchableOpacity
          disabled={sectionIdx === 0}
          onPress={() => setSectionIdx((i) => Math.max(0, i - 1))}
          style={[styles.navBtn, sectionIdx === 0 && styles.navBtnDisabled]}
        >
          <Ionicons name="chevron-back" size={18} color={theme.text} />
          <Text style={[styles.navBtnText, { color: theme.text }]}>Previous</Text>
        </TouchableOpacity>

        <TouchableOpacity onPress={() => setTocOpen(true)}>
          <Text style={[styles.bottomCenterLabel, { color: theme.muted }]}>
            {current.title}
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          disabled={sectionIdx >= total - 1}
          onPress={() => setSectionIdx((i) => Math.min(total - 1, i + 1))}
          style={[styles.navBtn, sectionIdx >= total - 1 && styles.navBtnDisabled]}
        >
          <Text style={[styles.navBtnText, { color: theme.text }]}>Next</Text>
          <Ionicons name="chevron-forward" size={18} color={theme.text} />
        </TouchableOpacity>
      </View>

      {/* Table of Contents Modal */}
      <Modal visible={tocOpen} transparent animationType="fade" onRequestClose={() => setTocOpen(false)}>
        <TouchableOpacity
          activeOpacity={1}
          style={styles.modalBackdrop}
          onPress={() => setTocOpen(false)}
        >
          <View
            style={[
              styles.modalSheet,
              { backgroundColor: theme.bg, borderColor: theme.border },
            ]}
          >
            <View style={styles.modalHeader}>
              <Text style={[styles.modalTitle, { color: theme.text }]}>Contents</Text>
              <TouchableOpacity onPress={() => setTocOpen(false)}>
                <Ionicons name="close" size={22} color={theme.muted} />
              </TouchableOpacity>
            </View>
            <ScrollView style={{ maxHeight: 420 }}>
              {sections.map((s, idx) => {
                const active = idx === sectionIdx;
                return (
                  <TouchableOpacity
                    key={s.slug}
                    style={[
                      styles.modalRow,
                      { borderBottomColor: theme.border },
                      active && { backgroundColor: theme.accentSoft },
                    ]}
                    onPress={() => {
                      setSectionIdx(idx);
                      setTocOpen(false);
                    }}
                  >
                    <Text style={[styles.modalNum, { color: theme.accent }]}>
                      {String(idx + 1).padStart(2, '0')}
                    </Text>
                    <Text
                      style={[
                        styles.modalItemText,
                        { color: active ? theme.accent : theme.text },
                        active && { fontWeight: '700' },
                      ]}
                    >
                      {s.title}
                    </Text>
                  </TouchableOpacity>
                );
              })}
            </ScrollView>
          </View>
        </TouchableOpacity>
      </Modal>

      {/* Theme & Font Size Modal */}
      <Modal
        visible={settingsOpen}
        transparent
        animationType="fade"
        onRequestClose={() => setSettingsOpen(false)}
      >
        <TouchableOpacity
          activeOpacity={1}
          style={styles.modalBackdrop}
          onPress={() => setSettingsOpen(false)}
        >
          <View
            style={[
              styles.modalSheet,
              { backgroundColor: theme.bg, borderColor: theme.border },
            ]}
          >
            <View style={styles.modalHeader}>
              <Text style={[styles.modalTitle, { color: theme.text }]}>Reading Preferences</Text>
              <TouchableOpacity onPress={() => setSettingsOpen(false)}>
                <Ionicons name="close" size={22} color={theme.muted} />
              </TouchableOpacity>
            </View>

            <View style={styles.prefBlock}>
              <Text style={[styles.prefLabel, { color: theme.muted }]}>PAPER THEME</Text>
              <View style={styles.themeRow}>
                {(['light', 'sepia', 'dark'] as ReaderThemeKey[]).map((key) => {
                  const opt = READER_THEMES[key];
                  const active = preferences.theme === key;
                  return (
                    <TouchableOpacity
                      key={key}
                      onPress={() => setReaderTheme(key)}
                      style={[
                        styles.themeSwatch,
                        {
                          backgroundColor: opt.bg,
                          borderColor: active ? theme.accent : opt.border,
                          borderWidth: active ? 2 : 1,
                        },
                      ]}
                    >
                      <Text style={{ color: opt.text, fontFamily: FONTS.serif, fontWeight: '700' }}>
                        {opt.label}
                      </Text>
                    </TouchableOpacity>
                  );
                })}
              </View>
            </View>

            <View style={styles.prefBlock}>
              <Text style={[styles.prefLabel, { color: theme.muted }]}>
                FONT SIZE ({preferences.fontSize}px)
              </Text>
              <View style={styles.fontRow}>
                <TouchableOpacity
                  onPress={() => adjustFontSize(-2)}
                  style={[styles.fontBtn, { borderColor: theme.border, backgroundColor: theme.surface }]}
                >
                  <Text style={[styles.fontBtnText, { color: theme.text }]}>A−</Text>
                </TouchableOpacity>
                <TouchableOpacity
                  onPress={() => adjustFontSize(2)}
                  style={[styles.fontBtn, { borderColor: theme.border, backgroundColor: theme.surface }]}
                >
                  <Text style={[styles.fontBtnText, { color: theme.text, fontSize: 19 }]}>A+</Text>
                </TouchableOpacity>
              </View>
            </View>
          </View>
        </TouchableOpacity>
      </Modal>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: {
    flex: 1,
  },
  center: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 12,
  },
  emptyTitle: {
    fontFamily: FONTS.serif,
    fontSize: 20,
    fontWeight: '700',
  },
  topBar: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 14,
    paddingVertical: 10,
    borderBottomWidth: 1,
  },
  iconBtn: {
    padding: 8,
    minWidth: 38,
    alignItems: 'center',
    justifyContent: 'center',
  },
  topCenter: {
    flex: 1,
    alignItems: 'center',
    paddingHorizontal: 8,
  },
  topBookTitle: {
    fontFamily: FONTS.serif,
    fontSize: 15,
    fontWeight: '700',
  },
  topMeta: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
  },
  topActions: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  aaBtn: {
    fontFamily: FONTS.serif,
    fontSize: 17,
    fontWeight: '700',
  },
  scrollContent: {
    paddingVertical: 34,
    paddingHorizontal: 24,
    alignItems: 'center',
  },
  page: {
    width: '100%',
    maxWidth: 700,
    gap: 18,
  },
  sectionMetaRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    flexWrap: 'wrap',
    gap: 8,
  },
  chapterTag: {
    fontFamily: FONTS.mono,
    fontSize: 11,
    letterSpacing: 1.4,
    fontWeight: '700',
  },
  factPill: {
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 999,
  },
  factText: {
    fontFamily: FONTS.mono,
    fontSize: 9.5,
    letterSpacing: 0.7,
    fontWeight: '700',
  },
  sectionHeading: {
    fontFamily: FONTS.serif,
    fontWeight: '700',
    letterSpacing: -0.4,
  },
  ornament: {
    width: 44,
    height: 2,
    borderRadius: 2,
    opacity: 0.7,
  },
  proseBlock: {
    gap: 16,
  },
  bulletList: {
    gap: 12,
    paddingTop: 6,
  },
  bulletRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 12,
  },
  bulletDot: {
    width: 6,
    height: 6,
    borderRadius: 3,
    marginTop: 12,
  },
  footerDivider: {
    marginTop: 28,
    paddingTop: 16,
    borderTopWidth: 1,
  },
  footerCaption: {
    fontFamily: FONTS.mono,
    fontSize: 11,
    textAlign: 'center',
  },
  bottomBar: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderTopWidth: 1,
    gap: 8,
  },
  navBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    paddingVertical: 6,
    paddingHorizontal: 8,
  },
  navBtnDisabled: {
    opacity: 0.3,
  },
  navBtnText: {
    fontFamily: FONTS.sans,
    fontSize: 13.5,
    fontWeight: '600',
  },
  bottomCenterLabel: {
    fontFamily: FONTS.serif,
    fontSize: 12.5,
    maxWidth: 180,
  },
  modalBackdrop: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.42)',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 20,
  },
  modalSheet: {
    width: '100%',
    maxWidth: 420,
    borderRadius: 16,
    borderWidth: 1,
    padding: 20,
    gap: 16,
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  modalTitle: {
    fontFamily: FONTS.serif,
    fontSize: 20,
    fontWeight: '700',
  },
  modalRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 14,
    paddingVertical: 12,
    paddingHorizontal: 10,
    borderBottomWidth: 1,
    borderRadius: 6,
  },
  modalNum: {
    fontFamily: FONTS.mono,
    fontSize: 12,
    fontWeight: '700',
    width: 24,
  },
  modalItemText: {
    fontFamily: FONTS.serif,
    fontSize: 15.5,
    flex: 1,
  },
  prefBlock: {
    gap: 10,
  },
  prefLabel: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    letterSpacing: 0.9,
    fontWeight: '700',
  },
  themeRow: {
    flexDirection: 'row',
    gap: 10,
  },
  themeSwatch: {
    flex: 1,
    paddingVertical: 14,
    borderRadius: 10,
    alignItems: 'center',
  },
  fontRow: {
    flexDirection: 'row',
    gap: 12,
  },
  fontBtn: {
    flex: 1,
    paddingVertical: 12,
    borderRadius: 10,
    borderWidth: 1,
    alignItems: 'center',
  },
  fontBtnText: {
    fontFamily: FONTS.serif,
    fontSize: 16,
    fontWeight: '700',
  },
});
