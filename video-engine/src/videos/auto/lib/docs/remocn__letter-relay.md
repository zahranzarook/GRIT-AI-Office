## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LetterRelay } from "../lib/remocn/remocn/letter-relay";

const LetterRelayScene = () => <LetterRelay word="launchpad" hop={8} mark={false} />;

export const RemotionRoot = () => (
  <Composition
    id="LetterRelay"
    component={LetterRelayScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each letter pops in, then hops over to its place in turn, squashing as it lands on a glowing floor; once the last one lands the spacing tightens to final kerning. Pass `word` for your own name and `hop` to set the pace. With `mark` on, a leading r is drawn as the Remocn R mark. It takes a `theme` prop and ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"remocn\"",
      description: "The wordmark to spell, hopped in letter by letter.",
    },
    {
      name: "hop",
      type: "number",
      default: "10",
      description: "Frames per hop; the next letter takes off as the previous one lands.",
    },
    {
      name: "lift",
      type: "number",
      default: "0.24",
      description: "Height of each hop, as a fraction of the letter size.",
    },
    {
      name: "floor",
      type: "boolean",
      default: "true",
      description: "Light pool on the floor the letters land on.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color each letter takes on while it is in the air.",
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
      default: "\"Manrope\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "mark",
      type: "boolean",
      default: "true",
      description: "Set the leading \"r\" as the Remocn R mark.",
    },
  ]}
/>