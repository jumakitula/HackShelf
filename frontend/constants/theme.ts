import { Platform } from 'react-native';
import { ReaderThemeKey } from '@/types/project';

export const COLORS = {
  ivory: '#FBF8F2',
  surface: '#F4EFE5',
  surfaceElevated: '#FFFFFF',
  border: '#E4DBCC',
  borderStrong: '#CFC3AF',
  forest: '#1F4E3D',
  forestDark: '#16382C',
  forestSoft: '#E6EFEA',
  charcoal: '#1E201D',
  inkMuted: '#5C6058',
  inkSubtle: '#7E8279',
  gold: '#9B6B2E',
  goldSoft: '#F5ECDC',
  danger: '#8B3A2F',
};

export const FONTS = {
  serif: Platform.select({
    ios: 'Georgia',
    android: 'serif',
    web: '"Georgia", "Iowan Old Style", "Palatino Linotype", "Book Antiqua", Palatino, serif',
    default: 'serif',
  }) as string,
  sans: Platform.select({
    ios: 'System',
    android: 'sans-serif',
    web: '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
    default: 'sans-serif',
  }) as string,
  mono: Platform.select({
    ios: 'Menlo',
    android: 'monospace',
    web: '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace',
    default: 'monospace',
  }) as string,
};

export interface ReaderTheme {
  key: ReaderThemeKey;
  label: string;
  bg: string;
  surface: string;
  text: string;
  muted: string;
  border: string;
  accent: string;
  accentSoft: string;
}

export const READER_THEMES: Record<ReaderThemeKey, ReaderTheme> = {
  light: {
    key: 'light',
    label: 'Ivory',
    bg: '#FBF8F2',
    surface: '#F2ECE0',
    text: '#1E201D',
    muted: '#5C6058',
    border: '#E2D9C9',
    accent: '#1F4E3D',
    accentSoft: '#E5EFE9',
  },
  sepia: {
    key: 'sepia',
    label: 'Sepia',
    bg: '#F1E6D2',
    surface: '#E6D8BE',
    text: '#3A2E21',
    muted: '#6E5A44',
    border: '#D6C4A5',
    accent: '#6E421B',
    accentSoft: '#E3D1B6',
  },
  dark: {
    key: 'dark',
    label: 'Night',
    bg: '#171918',
    surface: '#212523',
    text: '#E6E2D8',
    muted: '#9FA49C',
    border: '#2F3532',
    accent: '#78B69B',
    accentSoft: '#22332C',
  },
};

export interface CoverPalette {
  bg: string;
  panel: string;
  accent: string;
  ink: string;
  muted: string;
  border: string;
}

export const COVER_PALETTES: CoverPalette[] = [
  { bg: '#1D4437', panel: '#265848', accent: '#E4C889', ink: '#F7F3E8', muted: '#C7D6CF', border: '#3D7360' },
  { bg: '#203142', panel: '#2B4258', accent: '#D9B675', ink: '#F5F2EB', muted: '#BFCAD4', border: '#415D78' },
  { bg: '#5C2A27', panel: '#713632', accent: '#E7CAA0', ink: '#FAF4EE', muted: '#DEC7C2', border: '#8D4E49' },
  { bg: '#3E4C3A', panel: '#4E6049', accent: '#DFC48F', ink: '#F8F5EC', muted: '#CFD6C9', border: '#6A7E64' },
  { bg: '#2F2C38', panel: '#3E3A4A', accent: '#D4B584', ink: '#F6F3EF', muted: '#C9C4D0', border: '#5A546A' },
  { bg: '#6E4B26', panel: '#855C31', accent: '#F2DDB0', ink: '#FCF8F0', muted: '#E5D3B8', border: '#A37746' },
  { bg: '#24464D', panel: '#2F5962', accent: '#E2C693', ink: '#F5F7F5', muted: '#BFCFD2', border: '#46747D' },
  { bg: '#45362D', panel: '#59463B', accent: '#E3C38F', ink: '#F9F4EC', muted: '#D5C7BC', border: '#755F51' },
];

export function getCoverPalette(title: string, category: string): CoverPalette {
  const key = `${title}|${category}`;
  let hash = 0;
  for (let i = 0; i < key.length; i += 1) {
    hash = (hash * 31 + key.charCodeAt(i)) >>> 0;
  }
  return COVER_PALETTES[hash % COVER_PALETTES.length];
}
