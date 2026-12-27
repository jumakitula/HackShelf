import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, FONTS } from '@/constants/theme';

interface BrandHeaderProps {
  subtitle?: string;
  count?: number;
}

export function BrandHeader({ subtitle, count }: BrandHeaderProps) {
  return (
    <View style={styles.wrap}>
      <View style={styles.brandRow}>
        <View style={styles.logoMark}>
          <Ionicons name="book" size={16} color={COLORS.ivory} />
        </View>
        <Text style={styles.brandName}>HackShelf</Text>
        {typeof count === 'number' && count > 0 ? (
          <View style={styles.countPill}>
            <Text style={styles.countText}>{count} editions</Text>
          </View>
        ) : null}
      </View>
      {subtitle ? <Text style={styles.subtitle}>{subtitle}</Text> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: {
    gap: 6,
  },
  brandRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    flexWrap: 'wrap',
  },
  logoMark: {
    width: 30,
    height: 30,
    borderRadius: 8,
    backgroundColor: COLORS.forest,
    alignItems: 'center',
    justifyContent: 'center',
  },
  brandName: {
    fontFamily: FONTS.serif,
    fontSize: 28,
    fontWeight: '700',
    color: COLORS.charcoal,
    letterSpacing: -0.5,
  },
  countPill: {
    backgroundColor: COLORS.forestSoft,
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 999,
    borderWidth: 1,
    borderColor: COLORS.border,
  },
  countText: {
    fontFamily: FONTS.mono,
    fontSize: 11,
    color: COLORS.forest,
    fontWeight: '600',
  },
  subtitle: {
    fontFamily: FONTS.sans,
    fontSize: 14,
    color: COLORS.inkMuted,
    lineHeight: 20,
    maxWidth: 620,
  },
});
