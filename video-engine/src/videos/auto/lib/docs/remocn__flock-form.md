## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FlockForm } from "../lib/remocn/remocn/flock-form";

const FlockFormScene = () => <FlockForm count={340} accent="#3B5BFD" />;

export const RemotionRoot = () => (
  <Composition
    id="FlockForm"
    component={FlockFormScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A flock flies in from the edges and snaps into an arrow with accent-coloured lead birds, then the arrow launches along a curved path and the birds stream back to land in the Remocn R mark. Pass `count` to change how many birds there are. The mark is built into the file; edit `REMOCN_R_PATH` to use another logo. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "count",
      type: "number",
      default: "340",
      description: "Number of birds. Formations resample to match.",
    },
    {
      name: "stagger",
      type: "number",
      default: "18",
      description: "Spread, in frames, of the birds' arrival into the arrow.",
    },
    {
      name: "birdSize",
      type: "number",
      default: "1",
      description: "Size of each bird relative to the formation spacing.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the lead birds on the arrow tip.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the sky gradient; pass \"transparent\" to drop it.",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships dark and light.",
    },
  ]}
/>