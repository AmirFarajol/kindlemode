import { StatusBar } from 'expo-status-bar';
import { useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, useWindowDimensions, View } from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';

import { EYE_CARE_TIPS, formatPath, WHOLE_SCREEN_GUIDE } from './src/guide';
import { clampSizeOffset, defaultPresetId, findPreset, iosFontFamily, presets } from './src/presets';

const SAMPLE = `The rain had stopped by the time she reached the harbour, and the town was quiet in the way that only seaside towns are quiet: not empty, but resting.

She found a bench beneath the old lamp and opened her book. For the first time in weeks there was nothing asking for her attention. Only the page, and the sound of the water.`;

type Tab = 'screen' | 'reader';

export default function App() {
  const [tab, setTab] = useState<Tab>('screen');
  const [presetId, setPresetId] = useState(defaultPresetId);
  const [sizeOffset, setSizeOffset] = useState(0);
  const { width } = useWindowDimensions();
  const p = findPreset(presetId);
  const fontSize = p.fontSize + sizeOffset;
  const serif = iosFontFamily(p.fontFamily);
  const body = { color: p.text, fontFamily: serif, fontSize: 17, lineHeight: 26 };

  return (
    <SafeAreaProvider>
      <SafeAreaView style={[styles.root, { backgroundColor: p.background }]}>
        <StatusBar style={p.id === 'night' ? 'light' : 'dark'} />

        <View style={styles.tabs} accessibilityRole="tablist">
          {(['screen', 'reader'] as Tab[]).map((t) => (
            <Pressable
              key={t}
              accessibilityRole="tab"
              accessibilityState={{ selected: tab === t }}
              onPress={() => setTab(t)}
              style={[styles.tab, { borderBottomColor: tab === t ? p.text : 'transparent' }]}
            >
              <Text style={{ color: p.text, fontSize: 16, fontWeight: tab === t ? '600' : '400' }}>
                {t === 'screen' ? 'Whole screen' : 'Reader'}
              </Text>
            </Pressable>
          ))}
        </View>

        {tab === 'screen' ? (
          <ScrollView contentContainerStyle={styles.guide}>
            <Text style={[body, styles.h1]}>Make your whole iPhone easier on the eyes</Text>
            <Text style={[body, { marginBottom: 20 }]}>
              Apple doesn't let apps change colours across the whole phone, but iOS has the settings built in. Set them up
              once:
            </Text>
            {WHOLE_SCREEN_GUIDE.map((step, i) => (
              <View key={step.title} style={[styles.card, { borderColor: p.accent }]}>
                <Text style={[body, styles.h2]}>
                  {i + 1}. {step.title}
                </Text>
                <Text style={[body, { color: p.accent, fontSize: 15 }]}>{formatPath(step.path)}</Text>
                <Text style={body}>{step.detail}</Text>
              </View>
            ))}
            <Text style={[body, styles.h2, { marginTop: 28 }]}>Rest your eyes</Text>
            {EYE_CARE_TIPS.map((tip) => (
              <Text key={tip} style={[body, { marginBottom: 8 }]}>
                • {tip}
              </Text>
            ))}
          </ScrollView>
        ) : (
          <>
            <ScrollView contentContainerStyle={{ paddingHorizontal: (width * p.marginPercent) / 100, paddingVertical: 32 }}>
              <Text style={{ color: p.text, fontFamily: serif, fontSize, lineHeight: fontSize * p.lineHeight }}>{SAMPLE}</Text>
            </ScrollView>
            <View style={[styles.bar, { borderTopColor: p.accent }]}>
              {presets.map((preset) => (
                <Pressable
                  key={preset.id}
                  accessibilityRole="button"
                  accessibilityState={{ selected: preset.id === p.id }}
                  accessibilityLabel={`${preset.name} preset`}
                  onPress={() => setPresetId(preset.id)}
                  style={[styles.chip, { backgroundColor: preset.background, borderColor: preset.id === p.id ? p.text : p.accent }]}
                >
                  <Text style={{ color: preset.text, fontSize: 13 }}>{preset.name}</Text>
                </Pressable>
              ))}
              <Pressable accessibilityLabel="Smaller text" onPress={() => setSizeOffset(clampSizeOffset(sizeOffset - 1))} style={styles.size}>
                <Text style={{ color: p.text }}>A−</Text>
              </Pressable>
              <Pressable accessibilityLabel="Larger text" onPress={() => setSizeOffset(clampSizeOffset(sizeOffset + 1))} style={styles.size}>
                <Text style={{ color: p.text, fontSize: 18 }}>A+</Text>
              </Pressable>
            </View>
          </>
        )}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  tabs: { flexDirection: 'row', justifyContent: 'center', gap: 24, paddingTop: 8 },
  tab: { minHeight: 44, justifyContent: 'center', paddingHorizontal: 8, borderBottomWidth: 2 },
  guide: { padding: 20, paddingBottom: 48 },
  h1: { fontSize: 26, lineHeight: 32, fontWeight: '600', marginBottom: 12 },
  h2: { fontWeight: '600', marginBottom: 4 },
  card: { borderWidth: StyleSheet.hairlineWidth, borderRadius: 8, padding: 14, marginBottom: 12, gap: 4 },
  bar: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, padding: 12, borderTopWidth: StyleSheet.hairlineWidth, alignItems: 'center' },
  chip: { paddingHorizontal: 12, minHeight: 44, justifyContent: 'center', borderRadius: 8, borderWidth: 1 },
  size: { minWidth: 44, minHeight: 44, alignItems: 'center', justifyContent: 'center' },
});
