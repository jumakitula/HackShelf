import React from 'react';
import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { ShelfProvider } from '@/hooks/useShelf';
import { COLORS } from '@/constants/theme';

export default function RootLayout() {
  return (
    <SafeAreaProvider>
      <ShelfProvider>
        <StatusBar style="dark" />
        <Stack
          screenOptions={{
            headerShown: false,
            contentStyle: { backgroundColor: COLORS.ivory },
          }}
        >
          <Stack.Screen name="(tabs)" />
          <Stack.Screen
            name="project/[id]"
            options={{
              animation: 'slide_from_right',
            }}
          />
          <Stack.Screen
            name="reader/[id]"
            options={{
              animation: 'fade',
            }}
          />
        </Stack>
      </ShelfProvider>
    </SafeAreaProvider>
  );
}
