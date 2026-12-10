## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LongVowel } from "../lib/remocn/remocn/long-vowel";

const LongVowelScene = () => <LongVowel word="Wow" repeat={6} rest="that was fast." />;

export const RemotionRoot = () => (
  <Composition
    id="LongVowel"
    component={LongVowelScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The word rises into place, then the chosen letter is drawn out with spring-driven copies that fan into a gradient trail; the caption words then slide up under it. Pass `word`, the `letter` to stretch (defaults to the first vowel), `repeat` for how many copies, and `rest` for the caption. It takes a `theme` prop and ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"Way\"",
      description: "The word whose vowel gets stretched.",
    },
    {
      name: "letter",
      type: "string",
      description: "Which letter to stretch; defaults to the first vowel.",
    },
    {
      name: "repeat",
      type: "number",
      default: "5",
      description: "How many extra copies of the letter are drawn out.",
    },
    {
      name: "stretchAt",
      type: "number",
      default: "28",
      description: "Frame the vowel starts to stretch.",
    },
    {
      name: "stagger",
      type: "number",
      default: "4",
      description: "Frames between the extra copies of the vowel drawing out.",
    },
    {
      name: "rest",
      type: "string",
      default: "\"less keyframing.\"",
      description: "Caption set in italic under the word; empty for none.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color that seeds the gradient across the stretched letters.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Override the background color; use \"transparent\" to composite over your own.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Fraunces\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      description: "Light or dark ground; the component ships both.",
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
  ]}
/>