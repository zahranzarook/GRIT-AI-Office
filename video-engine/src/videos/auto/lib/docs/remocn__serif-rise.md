## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SerifRise } from "../lib/remocn/remocn/serif-rise";

const SerifRiseScene = () => (
  <SerifRise lines={["From rough cut", "to final cut."]} highlight="final cut." />
);

export const RemotionRoot = () => (
  <Composition
    id="SerifRise"
    component={SerifRiseScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Large serif lines rise into place one after another under thin rules, then a sweep lights the highlight phrase in the accent colour. Pass `lines` and `highlight`; it ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "lines",
      type: "string[]",
      default: "[\"From rough cut\", \"to final cut.\"]",
      description: "Headline lines, each rising in turn.",
    },
    {
      name: "highlight",
      type: "string",
      default: "\"final cut.\"",
      description: "Phrase set in the accent colour.",
    },
    {
      name: "stagger",
      type: "number",
      default: "1.5",
      description: "Frames between letters as they rise in.",
    },
    {
      name: "accent",
      type: "string",
      description: "Highlight colour (any CSS colour).",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Overrides the theme background colour.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Bricolage Grotesque\"",
      description: "Typeface for the lines; a variable face with a weight axis works best. Load the font in your project first.",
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
      description: "Playback multiplier; above 1 plays faster.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Colour scheme; ships light and dark.",
    },
  ]}
/>