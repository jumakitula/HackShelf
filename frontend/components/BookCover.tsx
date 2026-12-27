import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { FONTS, getCoverPalette } from '@/constants/theme';

interface BookCoverProps {
  title: string;
  hackathonName: string;
  year: number;
  award: string;
  category: string;
  technologies?: string[];
  size?: 'sm' | 'md' | 'lg';
}

const DIMENSIONS = {
  sm: { width: 148, height: 204, titleSize: 18, pad: 14, radius: 10 },
  md: { width: 184, height: 252, titleSize: 22, pad: 16, radius: 12 },
  lg: { width: 256, height: 344, titleSize: 30, pad: 22, radius: 14 },
};

export function BookCover({
  title,
  hackathonName,
  year,
  award,
  category,
  technologies = [],
  size = 'md',
}: BookCoverProps) {
  const palette = getCoverPalette(title, category);
  const dim = DIMENSIONS[size];
  const shortHackathon =
    hackathonName.length > 24 ? `${hackathonName.slice(0, 22).trim()}…` : hackathonName;
  const topTech = technologies.slice(0, 2).join(' · ');

  return (
    <View
      style={[
        styles.outer,
        {
          width: dim.width,
          height: dim.height,
          backgroundColor: palette.bg,
          borderRadius: dim.radius,
          padding: 7,
        },
      ]}
    >
      {/* Subtle book spine highlight on the left */}
      <View
        style={[
          styles.spine,
          {
            backgroundColor: palette.border,
            borderTopLeftRadius: dim.radius,
            borderBottomLeftRadius: dim.radius,
          },
        ]}
      />

      {/* Inner foil-framed edition plate */}
      <View
        style={[
          styles.inner,
          {
            borderColor: palette.border,
            borderRadius: dim.radius - 4,
            padding: dim.pad,
            backgroundColor: palette.panel,
          },
        ]}
      >
        <View style={styles.topRow}>
          <Text
            numberOfLines={1}
            style={[styles.categoryLabel, { color: palette.accent }]}
          >
            {category.toUpperCase()}
          </Text>
          <Text style={[styles.yearLabel, { color: palette.accent }]}>{year}</Text>
        </View>

        <View style={[styles.rule, { backgroundColor: palette.accent, opacity: 0.45 }]} />

        <View style={styles.centerBlock}>
          <Text
            numberOfLines={3}
            style={[
              styles.title,
              {
                color: palette.ink,
                fontSize: dim.titleSize,
                lineHeight: dim.titleSize * 1.16,
              },
            ]}
          >
            {title}
          </Text>
          <Text
            numberOfLines={2}
            style={[
              styles.award,
              { color: palette.accent, fontSize: size === 'lg' ? 12 : 10 },
            ]}
          >
            ★ {award}
          </Text>
        </View>

        <View style={styles.bottomBlock}>
          <View style={[styles.rule, { backgroundColor: palette.border, marginBottom: 8 }]} />
          <Text numberOfLines={1} style={[styles.hackathon, { color: palette.ink }]}>
            {shortHackathon}
          </Text>
          {topTech ? (
            <Text numberOfLines={1} style={[styles.techLine, { color: palette.muted }]}>
              {topTech}
            </Text>
          ) : null}
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  outer: {
    position: 'relative',
    overflow: 'hidden',
    shadowColor: '#1E201D',
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.16,
    shadowRadius: 16,
    elevation: 6,
  },
  spine: {
    position: 'absolute',
    left: 0,
    top: 0,
    bottom: 0,
    width: 6,
    opacity: 0.55,
  },
  inner: {
    flex: 1,
    borderWidth: 1,
    justifyContent: 'space-between',
    marginLeft: 3,
  },
  topRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    gap: 6,
  },
  categoryLabel: {
    fontFamily: FONTS.mono,
    fontSize: 8.5,
    letterSpacing: 1.1,
    flexShrink: 1,
  },
  yearLabel: {
    fontFamily: FONTS.mono,
    fontSize: 9.5,
    fontWeight: '700',
  },
  rule: {
    height: 1,
    width: '100%',
    marginTop: 7,
  },
  centerBlock: {
    flex: 1,
    justifyContent: 'center',
    paddingVertical: 10,
    gap: 8,
  },
  title: {
    fontFamily: FONTS.serif,
    fontWeight: '700',
    letterSpacing: -0.3,
  },
  award: {
    fontFamily: FONTS.sans,
    fontWeight: '600',
    letterSpacing: 0.3,
    textTransform: 'uppercase',
  },
  bottomBlock: {
    gap: 3,
  },
  hackathon: {
    fontFamily: FONTS.serif,
    fontSize: 11,
    fontWeight: '600',
    letterSpacing: 0.1,
  },
  techLine: {
    fontFamily: FONTS.mono,
    fontSize: 9,
    opacity: 0.9,
  },
});
