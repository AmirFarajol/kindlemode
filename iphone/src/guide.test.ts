import { EYE_CARE_TIPS, formatPath, WHOLE_SCREEN_GUIDE } from './guide';

describe('whole-screen guide', () => {
  it('starts every path in Settings and gives an action', () => {
    for (const step of WHOLE_SCREEN_GUIDE) {
      expect(step.path[0]).toBe('Settings');
      expect(step.detail.length).toBeGreaterThan(10);
    }
  });

  it('covers grayscale, tint, white point and the shortcut', () => {
    const text = WHOLE_SCREEN_GUIDE.map((s) => s.path.join(' ') + ' ' + s.detail).join(' ');
    for (const word of ['Greyscale', 'Colour Tint', 'Reduce White Point', 'Accessibility Shortcut']) {
      expect(text).toContain(word);
    }
  });

  it('formats paths for display', () => {
    expect(formatPath(['Settings', 'Accessibility'])).toBe('Settings › Accessibility');
  });

  it('includes the 20-20-20 rule', () => {
    expect(EYE_CARE_TIPS[0]).toMatch(/20 minutes/);
  });
});
