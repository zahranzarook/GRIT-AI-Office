## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { NoButs } from "../lib/remocn/remocn/no-buts";

const NoButsScene = () => (
  <NoButs
    exchanges={[
      { objection: "But I am not a designer.", reply: "You do not need to be." },
      { objection: "But…", reply: "Go on. We will wait." },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="NoButs"
    component={NoButsScene}
    durationInFrames={510}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each exchange builds a muted objection word by word at the top right, then a larger reply along the bottom left; the next exchange pushes the previous one away, and the final reply turns the accent color. Pass `exchanges` as `{ objection, reply }` pairs. Timing compresses to fit the composition; 226 frames is the uncompressed length of the three defaults. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "exchanges",
      type: "{ objection: string; reply: string }[]",
      default: "DEFAULT_EXCHANGES",
      description: "Objection and reply pairs, played in order.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2.5",
      description: "Frames between words of a reply rising in.",
    },
    {
      name: "pause",
      type: "number",
      default: "26",
      description: "Frames between one reply landing and the next objection.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the final reply; overrides the theme accent.",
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
      default: "\"Hubot Sans\"",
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