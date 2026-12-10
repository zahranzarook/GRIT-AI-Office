## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RomanEdition } from "../lib/remocn/remocn/roman-edition";

const RomanEditionScene = () => (
  <RomanEdition value={14} eyebrow="Launch Week" tagline="Five days of new scenes, one every morning." />
);

export const RemotionRoot = () => (
  <Composition
    id="RomanEdition"
    component={RomanEditionScene}
    durationInFrames={320}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The band wipes in and the numeral ticks through the sequence from `from` to `value`, slow at first, quick through the middle, then easing onto the final edition. The tagline rises in after it lands. Pass `value`, `eyebrow` and `tagline`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "14",
      description: "Final edition number, drawn as a Roman numeral.",
    },
    {
      name: "from",
      type: "number",
      default: "1",
      description: "Edition number the sequence starts from.",
    },
    {
      name: "eyebrow",
      type: "string",
      default: "\"Launch Week\"",
      description: "Header text above the numeral.",
    },
    {
      name: "tagline",
      type: "string",
      default: "\"Five days of new scenes, one every morning.\"",
      description: "Line that rises in word by word under the band.",
    },
    {
      name: "showNumber",
      type: "boolean",
      default: "true",
      description: "Show the plain edition number at the top right.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between tagline words rising in.",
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
      name: "band",
      type: "string",
      description: "Fill of the band behind the numeral; overrides the theme.",
    },
    {
      name: "background",
      type: "string",
      description: "Background color override.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Archivo\"",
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
      description: "Color theme, \"dark\" or \"light\".",
    },
  ]}
/>