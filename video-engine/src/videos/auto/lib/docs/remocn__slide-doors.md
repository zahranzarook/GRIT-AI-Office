## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SlideDoors } from "../lib/remocn/remocn/slide-doors";

const SlideDoorsScene = () => (
  <SlideDoors lines={["Scenes that move.", "Code you own.", "Arriving in your repo."]} highlight="repo." />
);

export const RemotionRoot = () => (
  <Composition
    id="SlideDoors"
    component={SlideDoorsScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each line slides apart like a pair of doors and the next line is revealed in the gap, ending with the last line and its highlight word in the accent colour. Pass `lines` and `highlight`; it ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "lines",
      type: "string[]",
      description: "Lines shown in turn; the last one gets the highlight.",
    },
    {
      name: "highlight",
      type: "string",
      default: "\"repo.\"",
      description: "Word or phrase set in the accent colour.",
    },
    {
      name: "hold",
      type: "number",
      default: "28",
      description: "Frames the final line holds.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the lines.",
    },
    {
      name: "accent",
      type: "string",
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
      description: "Overrides the theme background colour.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Plus Jakarta Sans\"",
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
      description: "Playback multiplier; above 1 plays faster.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Colour scheme; ships light and dark.",
    },
  ]}
/>