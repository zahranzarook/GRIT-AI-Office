## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RankClimb } from "../lib/remocn/remocn/rank-climb";

const RankClimbScene = () => (
  <RankClimb brand="remocn" from={8} to={1} eyebrow="Product of the day" caption="on the leaderboard" />
);

export const RemotionRoot = () => (
  <Composition
    id="RankClimb"
    component={RankClimbScene}
    durationInFrames={350}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The list builds, then the brand's row overtakes the rows above it one at a time, speeding up, until it lands at the target rank and the win callout settles. Pass `items` (label and votes), `brand` (a label from the list), `from`, `to`, `eyebrow` and `caption`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "items",
      type: "RankItem[]",
      default: "DEFAULT_ITEMS",
      description: "Entries with label and vote count; the brand row is picked from these.",
    },
    {
      name: "brand",
      type: "string",
      default: "\"remocn\"",
      description: "Label of the entry that climbs.",
    },
    {
      name: "from",
      type: "number",
      default: "8",
      description: "Starting rank of the brand, 1 is the top.",
    },
    {
      name: "to",
      type: "number",
      default: "1",
      description: "Final rank of the brand.",
    },
    {
      name: "eyebrow",
      type: "string",
      default: "\"Product of the day\"",
      description: "Small line above the winning rank.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"on Product Hunt\"",
      description: "Line shown beside the final rank.",
    },
    {
      name: "climbAt",
      type: "number",
      default: "28",
      description: "Frame at which the brand starts to climb.",
    },
    {
      name: "finalSwap",
      type: "number",
      default: "22",
      description: "Frames for the final overtake into the top spot.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      name: "fontFamily",
      type: "string",
      default: "\"Bricolage Grotesque\"",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color theme, \"dark\" or \"light\".",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>