import data from '../../shared/reading-presets.json';

export type Preset = {
  id: string;
  name: string;
  background: string;
  text: string;
  accent: string;
  fontFamily: 'serif' | 'sans-serif';
  fontSize: number;
  lineHeight: number;
  marginPercent: number;
};

export const presets = data.presets as Preset[];
export const defaultPresetId: string = data.default;

export const MIN_SIZE_OFFSET = -8;
export const MAX_SIZE_OFFSET = 20;

export function findPreset(id: string): Preset {
  return presets.find((p) => p.id === id) ?? presets.find((p) => p.id === defaultPresetId) ?? presets[0];
}

export function clampSizeOffset(offset: number): number {
  return Math.max(MIN_SIZE_OFFSET, Math.min(MAX_SIZE_OFFSET, offset));
}

/** Font family names iOS understands for each preset family. */
export function iosFontFamily(family: Preset['fontFamily']): string {
  return family === 'serif' ? 'Georgia' : 'System';
}
