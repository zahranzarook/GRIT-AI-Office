## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { StackLetters } from "../lib/remocn/remocn/stack-letters";

const StackLettersScene = () => <StackLetters word="SHIPPED" accent="#3B5BFD" />;

export const RemotionRoot = () => (
  <Composition
    id="StackLetters"
    component={StackLettersScene}
    durationInFrames={270}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Letters drop in one by one and stack into a tower, which rocks and topples; each letter then tumbles and lands in a row that spells the word, ticking a ground rule as it lands. Pass `word` (a short caps word works best) and `accent`.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"STACK\"",
      description: "The word to stack; short caps words fit best.",
    },
    {
      name: "stagger",
      type: "number",
      default: "8",
      description: "Frames between letters dropping onto the stack.",
    },
    {
      name: "hold",
      type: "number",
      default: "9",
      description: "Frames the full stack stands before it rocks and topples.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the landing ticks on the ground rule.",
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
      default: "\"Space Grotesk\"",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme; ships dark and light.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier for the whole timeline.",
    },
  ]}
/>