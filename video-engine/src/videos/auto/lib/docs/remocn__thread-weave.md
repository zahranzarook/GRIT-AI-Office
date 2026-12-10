## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ThreadWeave } from "../lib/remocn/remocn/thread-weave";

const ThreadWeaveScene = () => (
  <ThreadWeave value="24" caption="frames per second" />
);

export const RemotionRoot = () => (
  <Composition
    id="ThreadWeave"
    component={ThreadWeaveScene}
    durationInFrames={350}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Warp threads set up the loom, then every row of the pattern is woven across in alternating directions until the figure appears in blue and orange cells. A caption settles under it. Pass `value` and `caption`, or set `motif` to `mark` to weave the Remocn mark; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"24\"",
      description: "Short figure to weave, as text.",
    },
    {
      name: "motif",
      type: "\"value\" | \"mark\"",
      default: "\"value\"",
      description: "Weave the value as text or the Remocn mark.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"frames per second\"",
      description: "Small line that settles under the cloth.",
    },
    {
      name: "weave",
      type: "number",
      default: "108",
      description: "Longest the weave may take, in frames; dense motifs speed up to fit.",
    },
    {
      name: "stats",
      type: "boolean",
      default: "true",
      description: "Shows the ends × picks counter under the cloth.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Space Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for highlights and small marks.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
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
      description: "Color theme, \"dark\" or \"light\".",
    },
  ]}
/>