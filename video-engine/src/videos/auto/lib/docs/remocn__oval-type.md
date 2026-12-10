## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { OvalType } from "../lib/remocn/remocn/oval-type";

const OvalTypeScene = () => <OvalType tagline={["Make", "it", "move"]} words={["Plan", "Cut", "Edit"]} accentWord={1} />;

export const RemotionRoot = () => (
  <Composition
    id="OvalType"
    component={OvalTypeScene}
    durationInFrames={230}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Capsules step left along a conveyor, stretching while they travel and bouncing tall when they land, each carrying one word from `words`. Then the `tagline` words land as tall poster ovals and the gaps close. Use `accentWord` to set one tagline word in italic serif; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "tagline",
      type: "string[]",
      default: "[\"Make\", \"it\", \"move\"]",
      description: "The poster row: one word per capsule, in reading order.",
    },
    {
      name: "words",
      type: "string[]",
      description: "Words that ride the capsules past the frame before the tagline lands.",
    },
    {
      name: "accentWord",
      type: "number",
      default: "1",
      description: "Index of the tagline word set in italic serif; -1 for none.",
    },
    {
      name: "beat",
      type: "number",
      default: "9",
      description: "Frames between two conveyor steps.",
    },
    {
      name: "landLen",
      type: "number",
      default: "18",
      description: "Frames the tagline takes to grow into the tall poster ovals.",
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
      default: "\"Instrument Sans\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark ground; ships both.",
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
      description: "Playback speed multiplier.",
    },
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "accent",
      type: "string",
      description: "Unused; kept for API parity, the capsules use a fixed gradient.",
    },
  ]}
/>