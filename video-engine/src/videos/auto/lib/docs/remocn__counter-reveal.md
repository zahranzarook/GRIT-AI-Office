In Remotion, Counter Reveal shows a huge word like "Beta" whose letter holes reveal a second line of text over a gradient background; the word then shrinks and drifts away to uncover the line. Use it for a one-word status beat such as Beta, Live or New in a launch video.

## How to build this in Remotion

You don't need to set up an SVG mask, `mix-blend-mode` or `background-clip: text` yourself. Install the component and pass the two lines:

```bash
npx shadcn@latest add @remocn/counter-reveal
```

The big word is drawn as SVG glyph outlines whose counters (the holes in B, a, e) are cut into an SVG `mask`, so the line behind shows through them. Letters rise in and the word shrinks away with `interpolate()` over `Easing` curves on a schedule from `timeline.ts`.

## Good to know

- Length: 128 frames of motion at 30 fps (256 at 60 fps) with the default props. The demo composition plays 132 frames, which adds a hold. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion are doubled, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads Sora (weight 500) itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.
- Built-in hole outlines exist only for the letters B, a, e and t, so "Beta" works out of the box. Other letters are drawn as plain text without see-through counters; for another word you would add outlines in the copied file.
- The gradient behind is a fixed blue mesh palette per theme; `accent` (default `#3B5BFD`) does not recolor it. Pass `background` with a solid color or `"transparent"` to replace it.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { CounterReveal } from "../lib/remocn/remocn/counter-reveal";

const CounterRevealScene = () => (
  <CounterReveal word="Beta" line="Out now." accent="#3B5BFD" />
);

export const RemotionRoot = () => (
  <Composition
    id="CounterReveal"
    component={CounterRevealScene}
    durationInFrames={264}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A giant front word rises letter by letter, then shrinks and drifts away so its counters open onto the second line behind it, which settles in. Pass `word` for the big text and `line` for the revealed line; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"Beta\"",
      description: "Huge front word. Letters with embedded outlines (the default \"Beta\")\nget real counter windows; any other letter falls back to live text.",
      description: "Large front word whose counters reveal the line",
    },
    {
      name: "line",
      type: "string",
      default: "\"Out now.\"",
      description: "The line seen through the counters, then revealed in full.",
      description: "Secondary line shown behind the word",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color (any valid CSS color)",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient behind the plate; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Sora\"",
      description: "Typeface for the copy. Sora loads by default; load any other face in your project first.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between the front word's letters as they rise.",
    },
    {
      name: "liftAt",
      type: "number",
      default: "66",
      description: "Frame the plate lifts away and uncovers the line.",
    },
    {
      name: "scale",
      type: "number",
      default: "1",
      description: "Size of the foreground around the frame's center; the background stays put.",
    },
    {
      name: "delay",
      type: "number",
      default: "0",
      description: "Frames to hold the first frame before anything moves.",
    },
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark palettes",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier",
    },
  ]}
/>

## Common questions

### How do I show a huge word like Beta with a second line visible through the holes in its letters?

Install Counter Reveal with `npx shadcn@latest add @remocn/counter-reveal`, pass `word` and `line`. The line shows through the letter counters, then the word shrinks away.

### Will it work with any word?

Only B, a, e and t have built-in hole outlines. Other letters render solid, so the effect needs letters with counters from that set unless you add outlines.

### Can I change the gradient?

Not with a prop. Pass `background` for a solid color or edit the palette in the copied file.

## Related effects

- [Mask Reveal Up](/docs/typography/mask-reveal-up): a clean line reveal through a mask.
- [Photo Fill Type](/docs/typography/photo-fill-type): a bold word that opens onto a photo.
- [Split Word](/docs/typography/split-word): a huge word sliced open for a status word.
- [Beta Thanks](/docs/typography/beta-thanks): an out-now beat with a thanks to testers.