## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TallyMarks } from "../lib/remocn/remocn/tally-marks";

const TallyMarksScene = () => <TallyMarks value={1240} label="videos rendered on launch day" />;

export const RemotionRoot = () => (
  <Composition
    id="TallyMarks"
    component={TallyMarksScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Hand-drawn tally strokes scratch in across the frame while the camera drifts over them, then straighten into neat tally groups before collapsing into a gradient total with a label beneath. Pass `value` and `label`; `rows` and `groupsPerRow` size the tally field and `accent` colors the numeral. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "1240",
      description: "The total the tally resolves into.",
    },
    {
      name: "label",
      type: "string",
      default: "\"videos rendered on launch day\"",
      description: "Caption under the total.",
    },
    {
      name: "rows",
      type: "number",
      default: "4",
      description: "How many rows of tally groups.",
    },
    {
      name: "groupsPerRow",
      type: "number",
      default: "9",
      description: "How many tally groups sit in each row.",
    },
    {
      name: "strokeWidth",
      type: "number",
      default: "9",
      description: "Thickness of a tally stroke, in pixels at 720p; scales with the frame.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between digits as the total rolls in.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "End color of the numeral gradient.",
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
      default: "\"Fraunces\"",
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
      description: "Light or dark palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
  ]}
/>