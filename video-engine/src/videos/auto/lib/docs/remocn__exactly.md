## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { Exactly } from "../lib/remocn/remocn/exactly";

const ExactlyScene = () => <Exactly rounds={[{ objection: "It’s just code.", reply: "Exactly." }]} />;

export const RemotionRoot = () => (
  <Composition
    id="Exactly"
    component={ExactlyScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each round types an objection, which drops away as the reply lands beside it and reflows into the final answer; the next round follows. Pass `rounds` (objection and reply pairs); it compresses to fit the composition length.

<PropsTable title="Props"
  rows={[
    {
      name: "rounds",
      type: "ExactlyRound[]",
      default: "DEFAULT_ROUNDS",
      description: "Objection and reply pairs, played in order.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between words as an objection builds.",
    },
    {
      name: "hold",
      type: "number",
      default: "30",
      description: "Frames an answered round holds before the next one starts.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the reply; defaults to the theme accent.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage fill color; pass \"transparent\" to overlay your own footage.",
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
      description: "Playback multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme; ships dark and light.",
    },
  ]}
/>