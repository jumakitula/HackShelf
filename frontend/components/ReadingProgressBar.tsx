import React from 'react';
import { StyleSheet, View } from 'react-native';
import { COLORS } from '@/constants/theme';

interface ReadingProgressBarProps {
  percent: number;
  height?: number;
  trackColor?: string;
  fillColor?: string;
}

export function ReadingProgressBar({
  percent,
  height = 3,
  trackColor = COLORS.border,
  fillColor = COLORS.forest,
}: ReadingProgressBarProps) {
  const clamped = Math.max(0, Math.min(100, percent));
  return (
    <View style={[styles.track, { height, backgroundColor: trackColor }]}>
      <View
        style={[
          styles.fill,
          { width: `${clamped}%`, height, backgroundColor: fillColor },
        ]}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  track: {
    width: '100%',
    borderRadius: 999,
    overflow: 'hidden',
  },
  fill: {
    borderRadius: 999,
  },
});
