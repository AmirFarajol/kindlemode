# Eye comfort in PaperTint

PaperTint aims to make long screen sessions more comfortable. It's not a medical device. If you have eye strain, headaches or vision changes that don't go away, see an optometrist.

## What each feature does

| Feature | What it changes | Why it helps |
|---|---|---|
| **Warm paper and soft ink** (all filters) | White becomes a paper colour and black becomes an ink colour (near-black, or brown for Sepia) | Bright, bluish white on a large screen is the main source of glare. Printed ink is never pure black, and slightly softer contrast is calmer for long reading while staying well above readability minimums. |
| **Ink weight** (all modes) | Mid-tones a little darker (gamma 1.05–1.3), so the soft edges of letters come out darker | Screen fonts are drawn thin and anti-aliased; on softer paper they can look faint. Printed and e-ink text looks solid. Pure white and the ink colour don't change, so contrast stays the same. |
| **Paper texture** (Mac) | A very faint grain, paper fibres and soft cloudiness over the whole screen, strongest in E-ink. The smooth modes also get gentle page lighting (edges up to 5% darker) | Real paper and e-ink panels are matte, not glassy. The grain is at most 5.5% opaque and mostly soft cloudiness, with very little fine speckle, so it never competes with the strokes of letters. It ignores clicks and is left out of screenshots. Switch it off in the menu. |
| **Less blue light** (Evening, Candlelight) | Cuts 44–64% of blue from white | Bright blue-rich light in the evening can delay sleepiness. Warmer, dimmer light before bed is gentler. |
| **E-ink** | Removes colour and matches an E Ink Carta panel: matte light-grey paper (#E6E3DA), near-black ink (#191817), about 14:1 contrast (Carta panels measure about 15–20:1), only **16 grey tones** like the real panel, and the strongest paper grain. Its **warm light** blends towards an amber front light (#EACDA2 paper, up to 36% less blue); on Automatic it is cool by day, then warms gradually over an hour from the Evening time (to half) and from the Candlelight time (to full), so you never see a sudden shift | Fewer bright, saturated colours competing for attention: calmer for reading. |
| **E-ink warm light** | Paper and ink blend towards amber, like an e-reader's front-light warmth, automatically through the evening | Less blue light at night without leaving E-ink. |
| **Automatic schedule** | Paper by day, Evening from 19:00, Candlelight from 22:00 (times adjustable) | Less blue light as the evening goes on, without having to remember to switch. |
| **Strength** (25–100%) | Blends between normal colours and the full filter | Start light and increase. Colour accuracy matters for photo or design work, so turn PaperTint off then. |
| **Smooth fades** | Changes happen over about a third of a second | No sudden flashes when switching modes. |
| **20-20-20 reminders** (optional) | Every 20 minutes: look about 6 m (20 ft) away for 20 seconds | We blink less and focus at one distance when reading screens. Short breaks relax the focusing muscles. |

## Readability guarantees

The automated tests check every filter, on every change, for these:

- Red ≥ green ≥ blue for both paper and ink. Every filter is warm, never cold.
- Text contrast (paper against ink) is at least **7:1**, the WCAG **AAA** level for body text (AA is 4.5:1). Candlelight is about 7:1, Sepia about 9:1, E-ink 12–14:1 depending on the warm light, and Paper about 16:1.
- Gamma ramps never go backwards. Only E-ink uses steps (16 tones, on purpose).
- Evening and Candlelight remove progressively more blue than Paper.

## Tips

- In daylight, use **Paper** or **Sepia** at 50–75%. In a dark room, use **Evening** or **Candlelight**.
- Also lower the screen's brightness at night. PaperTint works on top of it.
- Keep the screen at arm's length and slightly below eye level.

## Honest limits

- The evidence that blue light *damages* eyes is weak. The better-supported benefits are less glare, more comfort, and gentler evening light for sleep timing.
- PaperTint doesn't reduce screen flicker (PWM). That's set by the display's hardware.

## Where the colours come from

- **E-ink:** E Ink Carta panels (Kindle Paperwhite, Kobo) have a light-grey, not white, background, a contrast of roughly 15–20:1 and 16 grey levels ([MobileRead wiki](https://wiki.mobileread.com/wiki/E_Ink_Carta), [E Ink](https://www.eink.com/brand/detail/Carta1000)).
- **Sepia:** the Kindle reading app's sepia theme uses cream paper (about #FBF0D9) and brown text (about #5F4B32) ([MobileRead forum](https://www.mobileread.com/forums/showthread.php?p=1418656)). PaperTint's Sepia ink is a little darker, for screens in daylight.
- **E-ink warm light, Evening and Candlelight:** modelled on an e-reader's warm front light (Kindle Paperwhite and Kobo "warmth"), turned further towards amber.
