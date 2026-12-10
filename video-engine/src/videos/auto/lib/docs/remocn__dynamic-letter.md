## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { DynamicLetter } from "../lib/remocn/remocn/dynamic-letter";

const DynamicLetterScene = () => (
  <DynamicLetter
    text="emocn"
    variants={["solid", "outline", "stripes", "dots"]}
    final="overflow"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="DynamicLetter"
    component={DynamicLetterScene}
    durationInFrames={220}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The R mark and wordmark hold still while one letter (the first o by default) cuts through treatments such as outline, stripes and dots, tightening on the beat, then lands on the `final` treatment as the poster. Pass `text`, `letterIndex`, `variants` and `final`. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      default: "\"emocn\"",
      description: "Lowercase letters set after the R mark.",
    },
    {
      name: "letterIndex",
      type: "number",
      description: "Index in text of the letter that changes.",
    },
    {
      name: "variants",
      type: "DynamicLetterVariant[]",
      default: "DEFAULT_VARIANTS",
      description: "Treatments the letter cuts through, in order.",
    },
    {
      name: "final",
      type: "DynamicLetterVariant",
      default: "\"overflow\"",
      description: "Treatment the letter lands on and holds.",
    },
    {
      name: "beat",
      type: "number",
      default: "8",
      description: "Frames per treatment at the start; cuts tighten from there.",
    },
    {
      name: "minBeat",
      type: "number",
      default: "5",
      description: "Shortest beat, in frames, the cuts tighten to.",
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
      description: "Accent colour for the mark and highlights; any CSS colour.",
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
      description: "Dark or light palette and ground.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
  ]}
/>