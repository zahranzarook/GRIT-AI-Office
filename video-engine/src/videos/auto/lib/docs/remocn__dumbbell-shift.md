## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { DumbbellShift } from "../lib/remocn/remocn/dumbbell-shift";

const DumbbellShiftScene = () => (
  <DumbbellShift
    beforeLabel="Before"
    afterLabel="With remocn"
    rows={[
      { label: "Launch videos", before: 2, after: 9 },
      { label: "Changelogs", before: 4, after: 7 },
      { label: "Social clips", before: 3, after: 19 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="DumbbellShift"
    component={DumbbellShiftScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Rows enter with a before dot and an after dot, the dots slide apart row by row, then the rows sort and the biggest gain is lit with a summary caption. Pass `rows` (label, before, after), plus `beforeLabel`, `afterLabel` and an optional `summaryCaption`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "rows",
      type: "DumbbellRow[]",
      default: "DEFAULT_ROWS",
      description: "Categories, each with a before and after value.",
    },
    {
      name: "beforeLabel",
      type: "string",
      default: "\"Before\"",
      description: "Legend text for the before dot.",
    },
    {
      name: "afterLabel",
      type: "string",
      default: "\"With remocn\"",
      description: "Legend text for the after dot.",
    },
    {
      name: "summaryCaption",
      type: "string",
      description: "Line under the summary; defaults to the winning row name.",
    },
    {
      name: "max",
      type: "number",
      description: "Axis maximum; defaults to a rounded value above the data.",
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
      default: "\"Schibsted Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "stagger",
      type: "number",
      default: "5",
      description: "Frames between rows as their dots start to slide.",
    },
    {
      name: "slideDuration",
      type: "number",
      default: "26",
      description: "Frames each dot takes to slide from its before value to its after value.",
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
      description: "Dark or light palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier.",
    },
  ]}
/>