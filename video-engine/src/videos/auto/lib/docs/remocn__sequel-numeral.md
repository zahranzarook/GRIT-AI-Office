## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SequelNumeral } from "../lib/remocn/remocn/sequel-numeral";

const SequelNumeralScene = () => (
  <SequelNumeral
    name="remocn"
    numeral="2"
    tagline="Part two. Out now."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SequelNumeral"
    component={SequelNumeralScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The name appears with a small superscript numeral, which drops and swells into a giant numeral beside it before the tagline fades in. Pass `name`, `numeral` and `tagline`; `accent` colours the numeral and is red by default. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Product name shown beside the numeral.",
    },
    {
      name: "numeral",
      type: "string",
      default: "\"2\"",
      description: "Numeral or short text that grows into the hero.",
    },
    {
      name: "tagline",
      type: "string",
      default: "\"Part two. Out now.\"",
      description: "Line that fades in under the lockup.",
    },
    {
      name: "accent",
      type: "string",
      default: "RED",
      description: "Colour of the giant numeral.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage fill colour; overrides the theme background.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Rubik\"",
      description: "Typeface for the numeral and tagline. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "hold",
      type: "number",
      default: "32",
      description: "Frames the numeral sits as a superscript before it drops and grows.",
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
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette and ground.",
    },
  ]}
/>