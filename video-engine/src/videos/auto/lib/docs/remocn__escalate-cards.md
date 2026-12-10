## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { EscalateCards } from "../lib/remocn/remocn/escalate-cards";

const EscalateCardsScene = () => (
  <EscalateCards words={["ONE", "CODEBASE", "EVERY", "LAUNCH"]} date="OCTOBER 30" accel={0.6} />
);

export const RemotionRoot = () => (
  <Composition
    id="EscalateCards"
    component={EscalateCardsScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

One word per card flashes in, each card shorter than the last, until the final word fills the frame and a date cuts in under it. Pass `words`, `date`, `firstBeat` and `accel`; it ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "words",
      type: "string[]",
      default: "[\"ONE\", \"CODEBASE\", \"EVERY\", \"LAUNCH\"]",
      description: "One word per card, smallest first. The last one fills the frame and holds.",
    },
    {
      name: "date",
      type: "string",
      default: "\"OCTOBER 30\"",
      description: "Small line that cuts in under the last card. Pass \"\" to hide.",
    },
    {
      name: "firstBeat",
      type: "number",
      default: "26",
      description: "Length of the first card in frames. Every next card is shorter.",
    },
    {
      name: "accel",
      type: "number",
      default: "0.6",
      description: "Each card lasts this share of the one before: below 1 the cuts accelerate.",
    },
    {
      name: "dateDelay",
      type: "number",
      default: "14",
      description: "Frames after the last cut before the date cuts in.",
    },
    {
      name: "push",
      type: "number",
      default: "0.045",
      description: "How far the last card pushes in over its hold, as a share of its size.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour (any CSS colour).",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill in place of the theme stage and the climax mesh; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Oswald\"",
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
      description: "Playback multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Colour scheme; ships light and dark.",
    },
  ]}
/>