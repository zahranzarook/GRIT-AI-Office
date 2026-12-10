## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { BenchmarkRace } from "../lib/remocn/remocn/benchmark-race";

const BenchmarkRaceScene = () => (
  <BenchmarkRace
    statement="12× faster"
    title="Cold render, 1080p · median of 50 runs"
    lanes={[
      { label: "remocn", seconds: 0.42, highlight: true },
      { label: "Kitebase", seconds: 2.38 },
      { label: "Before", seconds: 5.06 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="BenchmarkRace"
    component={BenchmarkRaceScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Lanes arrive and race on a shared clock; the highlighted lane hits the finish first and its time freezes with a pulse while the others dim and keep crawling. The camera then glides down and the `statement` rolls in above. Pass `lanes` (label, seconds, optional highlight), `statement` and `title`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "lanes",
      type: "BenchmarkLane[]",
      default: "DEFAULT_LANES",
      description: "Lanes to race, each with a label, finish time and optional highlight.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"s\"",
      description: "Suffix on the clocks.",
    },
    {
      name: "statement",
      type: "string",
      default: "\"12× faster\"",
      description: "Lands above the lanes after the hit. A leading number rolls in.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Cold render, 1080p · median of 50 runs\"",
      description: "Small caption over the lanes: what was measured.",
    },
    {
      name: "note",
      type: "string",
      default: "\"lower is better\"",
      description: "Faint note at the right of the caption row.",
    },
    {
      name: "decimals",
      type: "number",
      default: "2",
      description: "Digits after the decimal point on the clocks.",
    },
    {
      name: "race",
      type: "number",
      default: "42",
      description: "Frames the product lane takes to cross the finish line; sets the clock scale.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the hero element.",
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
      default: "\"Geist\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      description: "Playback multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette.",
    },
  ]}
/>