## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MagnitudePush } from "../lib/remocn/remocn/magnitude-push";

const MagnitudePushScene = () => (
  <MagnitudePush value="1000" suffix="×" label="fewer keyframes to set by hand" />
);

export const RemotionRoot = () => (
  <Composition
    id="MagnitudePush"
    component={MagnitudePushScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The first digit rises alone, then every further digit pushes in with a spring while the camera pulls back to keep the whole figure in frame. A caption settles last. Pass `value`, `suffix` and `label`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"1000\"",
      description: "Figure as a string; each character after the first pushes in.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"×\"",
      description: "Text drawn after the figure, such as a multiplier sign.",
    },
    {
      name: "label",
      type: "string",
      default: "\"fewer keyframes to set by hand\"",
      description: "Caption that rises in word by word under the figure.",
    },
    {
      name: "pushGap",
      type: "number",
      default: "15",
      description: "Frames between one digit pushing in and the next.",
    },
    {
      name: "stagger",
      type: "number",
      default: "4",
      description: "Frames between label words as they rise.",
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
      default: "\"Schibsted Grotesk\"",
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