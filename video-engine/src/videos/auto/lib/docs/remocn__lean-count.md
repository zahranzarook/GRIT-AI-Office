## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LeanCount } from "../lib/remocn/remocn/lean-count";

const LeanCountScene = () => (
  <LeanCount value={3.2} suffix="×" label="Faster renders on the laptop you already own." />
);

export const RemotionRoot = () => (
  <Composition
    id="LeanCount"
    component={LeanCountScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The label words rise in while the figure counts from `from` up to `value` in `steps` surges, each surge swinging the slant from leaning back to leaning forward. The suffix is drawn in the accent color. Pass `value`, `suffix` and `label` to make it yours; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "3.2",
      description: "Final number the figure counts up to.",
    },
    {
      name: "from",
      type: "number",
      default: "1",
      description: "Number the count starts from.",
    },
    {
      name: "decimals",
      type: "number",
      default: "1",
      description: "Decimal places shown while counting.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"\"",
      description: "Text drawn before the number, such as a currency sign.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"×\"",
      description: "Text drawn after the number, in the accent color.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Faster renders on the laptop you already own.\"",
      description: "Short sentence that rises in word by word at the top left.",
    },
    {
      name: "lean",
      type: "number",
      default: "14",
      description: "Slant angle in degrees at the extremes of each surge.",
    },
    {
      name: "steps",
      type: "number",
      default: "3",
      description: "Number of count surges the figure is split into.",
    },
    {
      name: "beat",
      type: "number",
      default: "16",
      description: "Frames between one surge and the next.",
    },
    {
      name: "accent",
      type: "string",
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
      description: "Background color override. Pass \"transparent\" to composite over other layers.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Bricolage Grotesque\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the figure.",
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