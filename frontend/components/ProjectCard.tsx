import React from 'react';
import { StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { ProjectSummary } from '@/types/project';
import { COLORS, FONTS } from '@/constants/theme';
import { BookCover } from './BookCover';
import { ReadingProgressBar } from './ReadingProgressBar';

interface ProjectCardProps {
  project: ProjectSummary;
  onPress: () => void;
  progressPercent?: number;
  saved?: boolean;
  compact?: boolean;
}

export function ProjectCard({
  project,
  onPress,
  progressPercent,
  saved = false,
  compact = false,
}: ProjectCardProps) {
  const coverSize = compact ? 'sm' : 'md';
  const cardWidth = compact ? 148 : 184;

  return (
    <TouchableOpacity
      activeOpacity={0.84}
      onPress={onPress}
      style={[styles.card, { width: cardWidth }]}
    >
      <View style={styles.coverWrap}>
        <BookCover
          title={project.title}
          hackathonName={project.hackathon_name}
          year={project.year}
          award={project.award}
          category={project.category}
          technologies={project.technologies}
          size={coverSize}
        />
        {saved ? (
          <View style={styles.savedBadge}>
            <Ionicons name="bookmark" size={12} color={COLORS.ivory} />
          </View>
        ) : null}
      </View>

      <View style={styles.meta}>
        <Text numberOfLines={1} style={styles.title}>
          {project.title}
        </Text>
        <Text numberOfLines={1} style={styles.sub}>
          {project.hackathon_name} · {project.year}
        </Text>
        <View style={styles.bottomRow}>
          <Text style={styles.readTime}>{project.reading_time_minutes} min read</Text>
          {typeof progressPercent === 'number' && progressPercent > 0 ? (
            <Text style={styles.progressText}>{progressPercent}%</Text>
          ) : null}
        </View>
        {typeof progressPercent === 'number' && progressPercent > 0 ? (
          <ReadingProgressBar percent={progressPercent} height={3} />
        ) : null}
      </View>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  card: {
    gap: 10,
  },
  coverWrap: {
    position: 'relative',
  },
  savedBadge: {
    position: 'absolute',
    top: 10,
    right: 10,
    width: 24,
    height: 24,
    borderRadius: 999,
    backgroundColor: 'rgba(31, 78, 61, 0.92)',
    alignItems: 'center',
    justifyContent: 'center',
  },
  meta: {
    gap: 3,
    paddingHorizontal: 2,
  },
  title: {
    fontFamily: FONTS.serif,
    fontSize: 15,
    fontWeight: '700',
    color: COLORS.charcoal,
  },
  sub: {
    fontFamily: FONTS.sans,
    fontSize: 12,
    color: COLORS.inkMuted,
  },
  bottomRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: 2,
    marginBottom: 2,
  },
  readTime: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    color: COLORS.inkSubtle,
  },
  progressText: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    color: COLORS.forest,
    fontWeight: '700',
  },
});
