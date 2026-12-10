## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LumenCount } from "../lib/remocn/remocn/lumen-count";

const LumenCountScene = () => <LumenCount value={200} suffix="+" label="components for your launch video" />;

export const RemotionRoot = () => (
  <Composition
    id="LumenCount"
    component={LumenCountScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A big number counts up on a dark stage while its fill brightens from dim to a glowing gradient, flares once on arrival and casts a soft reflection on the floor; the caption fades in underneath. Pass `value` and `label`, plus optional `suffix` and `eyebrow`. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "200",
      description: "The number the count lands on.",
    },
    {
      name: "from",
      type: "number",
      default: "1",
      description: "Starting number; the count climbs on a log curve from here.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"\"",
      description: "Text appended to the number, such as a plus sign.",
    },
    {
      name: "label",
      type: "string",
      default: "\"components, ready to light up your launch video\"",
      description: "Caption under the number.",
    },
    {
      name: "eyebrow",
      type: "string",
      default: "\"\"",
      description: "Small line above the number; hidden when empty.",
    },
    {
      name: "countFrames",
      type: "number",
      default: "52",
      description: "Frames the count takes to climb to the value; the flare and label follow it.",
    },
    {
      name: "glow",
      type: "number",
      default: "1",
      description: "Strength of the bloom around the number; 0 turns it off.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Base color of the glow gradient.",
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
      default: "\"Geist\"",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>