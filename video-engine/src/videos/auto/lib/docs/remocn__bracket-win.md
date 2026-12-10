## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { BracketWin } from "../lib/remocn/remocn/bracket-win";

const BracketWinScene = () => (
  <BracketWin title="CHAMPION" caption="Season one" theme="dark" />
);

export const RemotionRoot = () => (
  <Composition
    id="BracketWin"
    component={BracketWinScene}
    durationInFrames={250}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Eight slots slide in, quarterfinals, semifinals and the final resolve in turn with scores ticking in, then the final node bursts into a gradient plate that slams in the champion title and logo. Pass your own `opponents`, `title`, `caption` and `rounds` labels. It ships dark and light through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "opponents",
      type: "string[]",
      description: "Seven opponent names in bracket order; the product holds the top-left seed.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Champion\"",
      description: "Word on the champion plate.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"Playoffs 2026 · 8 teams · 0 maps dropped\"",
      description: "Small line shown under the champion plate.",
    },
    {
      name: "rounds",
      type: "[string, string, string]",
      description: "Three round labels: quarterfinal, semifinal and final.",
    },
    {
      name: "roundLength",
      type: "number",
      default: "20",
      description: "Frames between one round resolving and the next.",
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
      description: "Color of the winner ticks on matches the product is not in.",
    },
    {
      name: "ink",
      type: "string",
      description: "Color of team names, scores and winner lines; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Tektur\"",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light stage styling.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>