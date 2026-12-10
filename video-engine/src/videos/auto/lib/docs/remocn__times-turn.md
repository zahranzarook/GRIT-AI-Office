## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TimesTurn } from "../lib/remocn/remocn/times-turn";

const TimesTurnScene = () => (
  <TimesTurn value="3" before="%" label="more launch cuts from the same storyboard" />
);

export const RemotionRoot = () => (
  <Composition
    id="TimesTurn"
    component={TimesTurnScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The figure rises in beside a small unit. A multiplication sign then turns in on the panel while the unit exits, the figure swells to fill the space, and the label rises in word by word. Pass `value`, `before` and `label`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"3\"",
      description: "Figure shown next to the multiplication sign.",
    },
    {
      name: "before",
      type: "string",
      default: "\"%\"",
      description: "Small unit shown first, which exits as the sign turns in.",
    },
    {
      name: "label",
      type: "string",
      default: "\"more launch cuts from the same storyboard\"",
      description: "Caption that rises in word by word under the figure.",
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
      name: "background",
      type: "string",
      description: "Background color override. Pass \"transparent\" to composite over other layers.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Familjen Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the figure.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between words of the label.",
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