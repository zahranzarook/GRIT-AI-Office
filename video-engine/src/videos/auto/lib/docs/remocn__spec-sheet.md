## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SpecSheet } from "../lib/remocn/remocn/spec-sheet";

const SpecSheetScene = () => (
  <SpecSheet title="Tech specs" highlight={3} rows={[{ label: "Resolution", value: "4K" }, { label: "Frame rate", value: "60 fps" }, { label: "Install", value: "1 command" }]} />
);

export const RemotionRoot = () => (
  <Composition
    id="SpecSheet"
    component={SpecSheetScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Hairline rules draw across and the labels and values reveal row by row, the values typing in. Then the highlighted row expands and its value grows in the accent gradient. Pass `rows`, `highlight` (row index), `title` and `name` (shown in the bottom lockup); it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "rows",
      type: "SpecRow[]",
      default: "DEFAULT_ROWS",
      description: "Table rows, each with a label and a value shown as text.",
    },
    {
      name: "highlight",
      type: "number",
      default: "3",
      description: "Zero-based index of the row that expands.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Tech specs\"",
      description: "Heading shown above the table.",
    },
    {
      name: "name",
      type: "string",
      default: "\"3.0\"",
      description: "Name shown next to the logo in the bottom lockup.",
    },
    {
      name: "stagger",
      type: "number",
      default: "5",
      description: "Frames between rows as the table builds.",
    },
    {
      name: "expandAt",
      type: "number",
      default: "62",
      description: "Frame the highlighted row starts to expand.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "React node shown in the lockup instead of the default Remocn logo.",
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
      default: "\"Instrument Sans\"",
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