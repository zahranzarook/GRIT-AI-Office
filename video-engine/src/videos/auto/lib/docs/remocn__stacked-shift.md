## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { StackedShift } from "../lib/remocn/remocn/stacked-shift";

const StackedShiftScene = () => (
  <StackedShift
    years={["2023", "2024", "2025"]}
    caption="of launch videos"
    series={[
      { label: "remocn", values: [6, 24, 52] },
      { label: "Kitebase", values: [34, 28, 18] },
      { label: "Other", values: [60, 48, 30] },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="StackedShift"
    component={StackedShiftScene}
    durationInFrames={356}
    fps={60}
    width={1280}
    height={720}
  />
);
```

One stacked share bar shifts from year to year, the segments sliding to new sizes with the year label changing, until the highlighted series reaches its final share and its caption lands. Pass `series` (label and one value per year), `years`, `highlight` and `caption`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "series",
      type: "StackedSeries[]",
      default: "DEFAULT_SERIES",
      description: "Series stacked in the bar, each with one value per year.",
    },
    {
      name: "years",
      type: "string[]",
      default: "DEFAULT_YEARS",
      description: "Year labels, one per value in each series.",
    },
    {
      name: "highlight",
      type: "number",
      default: "0",
      description: "Index of the series that gets the gradient.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"of launch videos\"",
      description: "Line under the final share.",
    },
    {
      name: "hold",
      type: "number",
      default: "54",
      description: "Frames from one year's shift to the next.",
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
      default: "\"Figtree\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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