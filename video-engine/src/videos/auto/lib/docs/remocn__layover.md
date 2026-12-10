## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { Layover } from "../lib/remocn/remocn/layover";

const LayoverScene = () => (
  <Layover from="Write it" word="here." stops={["w", "every"]} to="Plays" />
);

export const RemotionRoot = () => (
  <Composition
    id="Layover"
    component={LayoverScene}
    durationInFrames={350}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The `from` phrase stays while `word` cycles through each entry in `stops` and settles on `to`. Pass `from`, `word`, `stops` and `to` to tell your own stop-by-stop story. It ships in light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "from",
      type: "string",
      default: "\"Write it\"",
      description: "Phrase that stays in place.",
    },
    {
      name: "word",
      type: "string",
      default: "\"here.\"",
      description: "Initial word in the cycling slot.",
    },
    {
      name: "stops",
      type: "string[]",
      default: "[\"w\", \"every\"]",
      description: "Words the slot passes through.",
    },
    {
      name: "to",
      type: "string",
      default: "\"Plays\"",
      description: "Word the line settles on.",
    },
    {
      name: "leg",
      type: "number",
      default: "22",
      description: "Frames for each hop of the word between stops.",
    },
    {
      name: "hold",
      type: "number",
      default: "20",
      description: "Frames the word holds at each stop.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color override; falls back to the theme accent.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background color override; falls back to the theme background.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Red Hat Display\"",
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
      description: "Ships light and dark; picks the palette.",
    },
  ]}
/>