## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PlusOpen } from "../lib/remocn/remocn/plus-open";

const PlusOpenScene = () => (
  <PlusOpen value="150" label="updates in this release" next="Here’s everything new." />
);

export const RemotionRoot = () => (
  <Composition
    id="PlusOpen"
    component={PlusOpenScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The figure rises in and a plus sign spins into place beside it, arms extending. The plus then opens, splitting the frame to reveal the next statement over a soft aurora ground. Pass `value`, `label` and `next`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"150\"",
      description: "Figure shown before the plus sign.",
    },
    {
      name: "label",
      type: "string",
      default: "\"updates in this release\"",
      description: "Small line under the figure before the plus opens.",
    },
    {
      name: "next",
      type: "string",
      default: "\"Here’s everything new.\"",
      description: "Statement revealed word by word once the plus opens.",
    },
    {
      name: "hold",
      type: "number",
      default: "56",
      description: "Frames before the plus starts to open; the statement follows it.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between words of the statement.",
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
      description: "Background color override. Pass \"transparent\" to composite over other layers.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Sora\"",
      description: "Typeface for the copy. Load the font in your project first.",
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