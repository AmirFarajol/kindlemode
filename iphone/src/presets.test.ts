import { clampSizeOffset, defaultPresetId, findPreset, iosFontFamily, presets } from './presets';

describe('presets', () => {
  it('loads the shared presets with a valid default', () => {
    expect(presets.length).toBeGreaterThan(0);
    expect(presets.map((p) => p.id)).toContain(defaultPresetId);
  });

  it('falls back to the default preset for unknown ids', () => {
    expect(findPreset('does-not-exist').id).toBe(defaultPresetId);
  });

  it('clamps the text size offset', () => {
    expect(clampSizeOffset(100)).toBe(20);
    expect(clampSizeOffset(-100)).toBe(-8);
    expect(clampSizeOffset(3)).toBe(3);
  });

  it('maps font families to iOS fonts', () => {
    expect(iosFontFamily('serif')).toBe('Georgia');
    expect(iosFontFamily('sans-serif')).toBe('System');
  });
});
