## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { CompactStat } from "../lib/remocn/remocn/compact-stat";

const CompactStatScene = () => <CompactStat value={1200000} decimals={1} label="frames rendered with remocn" />;

export const RemotionRoot = () => (
  <Composition
    id="CompactStat"
    component={CompactStatScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The full number rises in digit by digit, then its trailing digits retract on a reel and a magnitude suffix (K, M, B or T) springs in; the shortened figure scales up in a gradient with a soft ground glow, under a caption. Pass `value` as the full number, with `decimals`, `prefix` and `label`; the suffix is picked automatically unless you pass `suffix`. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "1200000",
      description: "The full number; it is shortened with a K, M, B or T suffix.",
    },
    {
      name: "decimals",
      type: "number",
      default: "1",
      description: "Decimal places on the shortened figure.",
    },
    {
      name: "suffix",
      type: "string",
      description: "Overrides the automatic magnitude suffix.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"\"",
      description: "Text before the number.",
    },
    {
      name: "label",
      type: "string",
      default: "\"frames rendered with remocn\"",
      description: "Caption under the figure.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the figure.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between characters as the full number rises in.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the gradient suffix and glow.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage background color; overrides the theme ground.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Hanken Grotesk\"",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>