## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SaidWho } from "../lib/remocn/remocn/said-who";

const SaidWhoScene = () => <SaidWho quote="Took me one evening." highlight="one evening" name="Tobias Lind" details={["backend engineer", "never edited a video before"]} />;

export const RemotionRoot = () => (
  <Composition
    id="SaidWho"
    component={SaidWhoScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A big serif quote appears word by word, then the attribution line builds beneath it a piece at a time: first the name, then each detail, while the quote slowly grows and its highlighted phrase turns to the accent color. Pass `quote`, `highlight`, `name` and `details`; it spaces the builds to fit the composition length.

<PropsTable title="Props"
  rows={[
    {
      name: "quote",
      type: "string",
      default: "\"Took me one evening.\"",
      description: "The quote text, without quote marks.",
    },
    {
      name: "highlight",
      type: "string",
      default: "\"one evening\"",
      description: "Phrase in the quote that turns to the accent color.",
    },
    {
      name: "name",
      type: "string",
      default: "\"Tobias Lind\"",
      description: "Speaker name, shown first in the attribution.",
    },
    {
      name: "details",
      type: "string[]",
      description: "Extra attribution phrases added one by one after the name.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between quote words as they rise in.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color for the highlighted phrase; defaults to the theme accent.",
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
      default: "\"Young Serif\"",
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