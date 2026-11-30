/**
 * iOS doesn't let apps change colours outside themselves, so the whole-screen look uses
 * Apple's built-in Accessibility settings. These steps are shown in the app.
 */
export type GuideStep = { title: string; path: string[]; detail: string };

export const WHOLE_SCREEN_GUIDE: GuideStep[] = [
  {
    title: 'Grey, e-ink look',
    path: ['Settings', 'Accessibility', 'Display & Text Size', 'Colour Filters'],
    detail: 'Turn on Colour Filters and choose Greyscale.',
  },
  {
    title: 'Warm paper tint',
    path: ['Settings', 'Accessibility', 'Display & Text Size', 'Colour Filters'],
    detail: 'Choose Colour Tint instead, then set Hue towards orange and Intensity to taste. (One filter at a time.)',
  },
  {
    title: 'Softer whites',
    path: ['Settings', 'Accessibility', 'Display & Text Size', 'Reduce White Point'],
    detail: 'Turn it on and start around 25%. It dims bright whites without lowering the backlight.',
  },
  {
    title: 'Less blue light in the evening',
    path: ['Settings', 'Display & Brightness', 'Night Shift'],
    detail: 'Schedule it from sunset to sunrise and slide Colour Temperature towards More Warm.',
  },
  {
    title: 'Switch on and off quickly',
    path: ['Settings', 'Accessibility', 'Accessibility Shortcut'],
    detail: 'Tick Colour Filters and Reduce White Point. Triple-click the side button to toggle them.',
  },
];

export const EYE_CARE_TIPS: string[] = [
  'Every 20 minutes, look at something about 6 metres (20 feet) away for 20 seconds.',
  'Keep the screen at arm’s length and a little below eye level.',
  'Blink fully and often — we blink less when reading screens.',
];

export function formatPath(path: string[]): string {
  return path.join(' › ');
}
