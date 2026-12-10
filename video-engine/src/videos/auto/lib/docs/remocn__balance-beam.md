## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { BalanceBeam } from "../lib/remocn/remocn/balance-beam";

const BalanceBeamScene = () => (
  <BalanceBeam
    items={["$4,800", "62 hours", "3 tools", "9 revisions"]}
    accentLabel="remocn"
    title="One block."
    subtitle="Outweighs the whole stack."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="BalanceBeam"
    component={BalanceBeamScene}
    durationInFrames={350}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Blocks labeled with costs drop one by one onto a seesaw and weigh it down, then the hero block lands on the other side and tips the beam while the title and subtitle fade in. Pass `items` (up to eight labels), `accentLabel` for the hero block, and `title` and `subtitle`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "items",
      type: "string[]",
      description: "Labels for the pile of blocks, up to eight.",
    },
    {
      name: "accentLabel",
      type: "string",
      default: "\"remocn\"",
      description: "Text on the hero block; Remocn draws the logo.",
    },
    {
      name: "title",
      type: "string",
      default: "\"One block.\"",
      description: "Headline shown after the beam tips.",
    },
    {
      name: "subtitle",
      type: "string",
      default: "\"Outweighs the whole stack.\"",
      description: "Line under the headline.",
    },
    {
      name: "stagger",
      type: "number",
      default: "9",
      description: "Frames between blocks dropping onto the beam.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the hero element.",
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
      default: "\"Instrument Serif\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette.",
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
      description: "Playback multiplier.",
    },
  ]}
/>