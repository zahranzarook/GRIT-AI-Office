## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SpeedTrap } from "../lib/remocn/remocn/speed-trap";

const SpeedTrapScene = () => (
  <SpeedTrap
    value={348}
    previous={300}
    unit="km/h"
    banner="Top speed"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SpeedTrap"
    component={SpeedTrapScene}
    durationInFrames={230}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A three-sector bar track snaps out and the readout floods up to the final value while a gradient bar races with it. On lock the number kicks, a banner wipes in, last year's mark drops onto the bar and the delta slice and comparison line appear. Pass `value`, `previous`, `max` and `unit`. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "348",
      description: "Speed the readout locks on.",
    },
    {
      name: "previous",
      type: "number",
      default: "300",
      description: "Last year's mark, drawn as a line on the bar. The delta is computed from it.",
    },
    {
      name: "max",
      type: "number",
      default: "360",
      description: "Full scale of the bar.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"km/h\"",
      description: "Unit after the number.",
    },
    {
      name: "banner",
      type: "string",
      default: "\"Top speed\"",
      description: "Banner that flashes when the readout locks.",
    },
    {
      name: "previousLabel",
      type: "string",
      default: "\"2025\"",
      description: "Label on the previous mark.",
    },
    {
      name: "comparison",
      type: "string",
      default: "\"vs last year\"",
      description: "Text after the delta, e.g. \"vs last year\".",
    },
    {
      name: "label",
      type: "string",
      default: "\"Speed trap · Sector 3\"",
      description: "Small label at the top left.",
    },
    {
      name: "lockAt",
      type: "number",
      default: "42",
      description: "Frame the readout locks on the value; the count runs up to it.",
    },
    {
      name: "sectors",
      type: "number",
      default: "3",
      description: "Number of sectors the bar is split into.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "The live dot next to the label.",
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
      default: "\"Sora\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      description: "Ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier; 1 is the designed pace.",
    },
  ]}
/>