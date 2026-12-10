## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RiddleClues } from "../lib/remocn/remocn/riddle-clues";

const RiddleCluesScene = () => (
  <RiddleClues
    clues={[
      { line: "It has scenes,", turn: "but no camera." },
      { line: "It has a timeline,", turn: "but no editor." },
    ]}
    closer={{ line: "Give up?", turn: "Answer on the 14th." }}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="RiddleClues"
    component={RiddleCluesScene}
    durationInFrames={460}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each clue shows a small numbered label and a `line` in white; a beat later its `turn` rises in the accent color beside or below it, then the clue lifts out and the next arrives. The `closer` is the last frame and stays on screen. Pass `clues` and `closer` as `{ line, turn }` pairs. Timing compresses if the composition is shorter than the 214 frames plus a short hold. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "clues",
      type: "{ line: string; turn: string }[]",
      default: "DEFAULT_CLUES",
      description: "Riddle clues played in order, each a setup line and an accent twist.",
    },
    {
      name: "closer",
      type: "{ line: string; turn: string }",
      default: "DEFAULT_CLOSER",
      description: "Final reveal frame that stays on screen after the clues.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Clue\"",
      description: "Word used in the small numbered label above each clue.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between words as a line rises in.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the clues and label.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the twist lines; overrides the theme accent.",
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
      default: "\"Funnel Display\"",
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
      description: "Light or dark palette.",
    },
  ]}
/>