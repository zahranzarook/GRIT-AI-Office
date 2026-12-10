## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SnapClick } from "../lib/remocn/remocn/snap-click";

const SnapClickScene = () => (
  <SnapClick
    text="emocn"
    label="Animations for Remotion"
    accent="#3B5BFD"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SnapClick"
    component={SnapClickScene}
    durationInFrames={210}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The two halves of the lockup slam together at a seam with a flash and a small shake, then `label` types in beneath it with a caret. Pass `text`, `label` and, to move the split, `seam`. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      default: "\"emocn\"",
      description: "Lowercase letters set after the R mark.",
    },
    {
      name: "seam",
      type: "[number, number]",
      description: "Where the lockup splits: glyph index and fraction of its width.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Animations for Remotion\"",
      description: "Small line typed under the lockup after the click.",
    },
    {
      name: "click",
      type: "number",
      default: "13",
      description: "Frame the two halves snap together; the label starts typing 11 frames later.",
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
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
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