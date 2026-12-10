## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TallCount } from "../lib/remocn/remocn/tall-count";

const TallCountScene = () => (
  <TallCount value={240} prefix="+" suffix="%" label="more watch time on launch posts that move" />
);

export const RemotionRoot = () => (
  <Composition
    id="TallCount"
    component={TallCountScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The caption rises in while the figure counts from `from` to `value`, growing wider as it goes, then springs up into place. Prefix and suffix such as plus and percent are part of the figure. Pass `value`, `prefix`, `suffix` and `label`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "240",
      description: "Final number the figure counts up to.",
    },
    {
      name: "from",
      type: "number",
      default: "0",
      description: "Number the count starts from.",
    },
    {
      name: "decimals",
      type: "number",
      default: "0",
      description: "Decimal places shown while counting.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"+\"",
      description: "Text drawn before the number.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"%\"",
      description: "Text drawn after the number.",
    },
    {
      name: "label",
      type: "string",
      default: "\"more watch time on launch posts that move\"",
      description: "Caption that rises in beside the figure.",
    },
    {
      name: "growDuration",
      type: "number",
      default: "58",
      description: "Frames the figure takes to count up and grow to full size.",
    },
    {
      name: "stretch",
      type: "number",
      default: "0.16",
      description: "How much taller the figure springs once it lands; 0 keeps it still.",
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
      description: "Text color of the label; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background color override. Pass \"transparent\" to composite over other layers.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Instrument Sans\"",
      description: "Typeface for the label; the figure keeps Roboto Flex, whose width axis it animates. Load the font in your project first.",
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