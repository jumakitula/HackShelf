import React from 'react';
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { COLORS, FONTS } from '@/constants/theme';

interface ChipOption {
  label: string;
  value: string;
  count?: number;
}

interface FilterChipsProps {
  title?: string;
  options: ChipOption[];
  selected: string | null;
  onSelect: (value: string | null) => void;
  showAll?: boolean;
}

export function FilterChips({
  title,
  options,
  selected,
  onSelect,
  showAll = true,
}: FilterChipsProps) {
  if (!options.length) return null;
  return (
    <View style={styles.wrap}>
      {title ? <Text style={styles.title}>{title}</Text> : null}
      <ScrollView
        horizontal
        showsHorizontalScrollIndicator={false}
        contentContainerStyle={styles.row}
      >
        {showAll ? (
          <TouchableOpacity
            onPress={() => onSelect(null)}
            style={[styles.chip, selected === null && styles.chipActive]}
          >
            <Text style={[styles.chipText, selected === null && styles.chipTextActive]}>
              All
            </Text>
          </TouchableOpacity>
        ) : null}
        {options.map((opt) => {
          const active = selected === opt.value;
          return (
            <TouchableOpacity
              key={opt.value}
              onPress={() => onSelect(active ? null : opt.value)}
              style={[styles.chip, active && styles.chipActive]}
            >
              <Text style={[styles.chipText, active && styles.chipTextActive]}>
                {opt.label}
                {typeof opt.count === 'number' ? ` · ${opt.count}` : ''}
              </Text>
            </TouchableOpacity>
          );
        })}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: {
    gap: 6,
  },
  title: {
    fontFamily: FONTS.mono,
    fontSize: 10.5,
    letterSpacing: 0.9,
    textTransform: 'uppercase',
    color: COLORS.inkSubtle,
  },
  row: {
    gap: 8,
    paddingRight: 16,
  },
  chip: {
    paddingHorizontal: 13,
    paddingVertical: 7,
    borderRadius: 999,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.surfaceElevated,
  },
  chipActive: {
    backgroundColor: COLORS.forest,
    borderColor: COLORS.forest,
  },
  chipText: {
    fontFamily: FONTS.sans,
    fontSize: 12.5,
    color: COLORS.charcoal,
    fontWeight: '500',
  },
  chipTextActive: {
    color: COLORS.ivory,
  },
});
