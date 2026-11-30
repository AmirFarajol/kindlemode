# Eye comfort in PaperTint

PaperTint aims to make long screen sessions more comfortable. It's not a medical device. If you have eye strain, headaches or vision changes that don't go away, see an optometrist.

## What each feature does

| Feature | What it changes | Why it helps |
|---|---|---|
| **Warm white point** (all filters) | Pure white becomes a soft paper colour; black stays black | Bright, bluish white on a large screen is the main source of glare. Keeping black black keeps text sharp. |
| **Less blue light** (Evening, Candlelight) | Cuts 47–73% of blue from white | Bright blue-rich light in the evening can delay sleepiness. Warmer, dimmer light before bed is gentler. |
| **E-ink** | Removes colour and lowers contrast to e-reader levels: matte grey paper (#E4DFD2) and soft charcoal ink (#2E2C29), about 10:1 instead of 21:1 | Fewer bright, saturated colours competing for attention: calmer for reading. |
| **Automatic schedule** | Paper by day, Evening from 19:00, Candlelight from 22:00 (times adjustable) | Less blue light as the evening goes on, without having to remember to switch. |
| **Strength** (25–100%) | Blends between normal colours and the full filter | Start light and increase. Colour accuracy matters for photo or design work, so turn PaperTint off then. |
| **Smooth fades** | Changes happen over about a third of a second | No sudden flashes when switching modes. |
| **20-20-20 reminders** (optional) | Every 20 minutes: look about 6 m (20 ft) away for 20 seconds | We blink less and focus at one distance when reading screens. Short breaks relax the focusing muscles. |

## Readability guarantees

The automated tests check every filter, on every change, for these:

- Red ≥ green ≥ blue at white. Every filter is warm, never cold.
- Text contrast (filtered white on black) is at least **4.5:1**, the WCAG AA level for body text. The dimmest filter, Candlelight, is about 5.9:1; Paper is about 19:1.
- Gamma ramps rise smoothly, with no colour banding or inversions.
- Evening and Candlelight remove progressively more blue than Paper.

## Tips

- In daylight, use **Paper** or **Sepia** at 50–75%. In a dark room, use **Evening** or **Candlelight**.
- Also lower the screen's brightness at night. PaperTint works on top of it.
- Keep the screen at arm's length and slightly below eye level.

## Honest limits

- The evidence that blue light *damages* eyes is weak. The better-supported benefits are less glare, more comfort, and gentler evening light for sleep timing.
- PaperTint doesn't reduce screen flicker (PWM). That's set by the display's hardware.
