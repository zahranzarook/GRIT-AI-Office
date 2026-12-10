## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ScriptCut } from "../lib/remocn/remocn/script-cut";

const ScriptCutScene = () => (
  <ScriptCut
    shots={["We wrote the launch as one line,", "cut it twice,", "and every piece became a shot."]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ScriptCut"
    component={ScriptCutScene}
    durationInFrames={400}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The whole script appears as a small line along the bottom, then accent ticks drop in to cut it into pieces. Each shot lights up in turn and its words fly up from the row to fill the frame at large size, then exit for the next. Pass `shots` as the script split into phrases; timing adapts to the composition length, and 176 frames assumes the three defaults in 200. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "shots",
      type: "string[]",
      default: "DEFAULT_SHOTS",
      description: "Script pieces in order; together they form the small line below.",
    },
    {
      name: "hold",
      type: "number",
      default: "32",
      description: "Frames the last shot holds at the end.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between words as a shot flies up from the script.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the copy.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the cut ticks and the lit shot.",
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
      default: "\"Epilogue\"",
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