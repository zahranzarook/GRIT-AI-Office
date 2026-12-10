## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LoopBreak } from "../lib/remocn/remocn/loop-break";

const LoopBreakScene = () => (
  <LoopBreak
    loop={["Render the cut.", "Spot a typo.", "Start over."]}
    fix="Change one word. Done."
    highlight="Done."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="LoopBreak"
    component={LoopBreakScene}
    durationInFrames={430}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The `loop` lines rise in one by one, hold, then rewind and replay faster on each of the `passes`. On the last pass the loop's final row is replaced by `fix`, which rises in sentence by sentence with the `highlight` phrase in the accent color while the earlier lines dim. Timing is tuned for a 215-frame composition and compresses if it is shorter. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "loop",
      type: "string[]",
      description: "Lines of the repeating loop; at least two.",
    },
    {
      name: "fix",
      type: "string",
      default: "\"Change one word. Done.\"",
      description: "Line that breaks the loop; each sentence gets its own row.",
    },
    {
      name: "highlight",
      type: "string",
      default: "\"Done.\"",
      description: "Phrase inside fix that turns accent-colored.",
    },
    {
      name: "passes",
      type: "number",
      default: "3",
      description: "How many times the loop plays before the break; minimum 2.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between words as a line rises in.",
    },
    {
      name: "hold",
      type: "number",
      default: "16",
      description: "Frames a pass holds before it rewinds.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color; overrides the theme accent.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"DM Sans\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>