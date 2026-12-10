## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RubyPress } from "../lib/remocn/remocn/ruby-press";

const RubyPressScene = () => (
  <RubyPress before="Subtitles for every market in" words={["a fortnight", "a morning", "one render"]} after="." />
);

export const RemotionRoot = () => (
  <Composition
    id="RubyPress"
    component={RubyPressScene}
    durationInFrames={340}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each entry in `words` is pressed down and swapped for the next inside a sentence built from `before` and `after`, with a small gloss rising above each. Pass `before`, `words` and `after`. It ships in light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "before",
      type: "string",
      default: "\"Subtitles for every market in\"",
      description: "Text before the swapping word.",
    },
    {
      name: "words",
      type: "string[]",
      description: "Words pressed in order.",
    },
    {
      name: "after",
      type: "string",
      default: "\".\"",
      description: "Text after the swapping word.",
    },
    {
      name: "hold",
      type: "number",
      default: "14",
      description: "Frames each state stays on screen before the next one.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between words as the lead line rises in.",
    },
    {
      name: "press",
      type: "number",
      default: "22",
      description: "Frames the gloss takes to press down into the line.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color override; falls back to the theme accent.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background color override; falls back to the theme background.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Zen Kaku Gothic New\"",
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
      description: "Ships light and dark; picks the palette.",
    },
  ]}
/>