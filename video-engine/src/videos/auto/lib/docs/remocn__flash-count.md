## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FlashCount } from "../lib/remocn/remocn/flash-count";

const FlashCountScene = () => <FlashCount value={3600} from={120} eyebrow="f/8  ·  1/250 s" flashAt={54} />;

export const RemotionRoot = () => (
  <Composition
    id="FlashCount"
    component={FlashCountScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A large light-weight number counts up from `from` and the number drifts and scales slightly into place. At `flashAt` the screen pops with a camera flash, the number lands on `value`, and the eyebrow with its marker dot and the caption fade in. Pass `value`, `from`, `label`, `eyebrow` and `flashAt`. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "3600",
      description: "The final number the count lands on.",
    },
    {
      name: "from",
      type: "number",
      default: "120",
      description: "The number the count starts from.",
    },
    {
      name: "decimals",
      type: "number",
      default: "0",
      description: "Decimal places shown on the number.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"\"",
      description: "Text placed before the number, such as a currency sign.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"\"",
      description: "Text placed after the number, such as a unit.",
    },
    {
      name: "label",
      type: "string",
      default: "\"frames in a two‑minute launch film\"",
      description: "Caption that fades in after the flash.",
    },
    {
      name: "eyebrow",
      type: "string",
      default: "\"f/8  ·  1/250 s\"",
      description: "Small exposure-style line shown with the caption.",
    },
    {
      name: "flashAt",
      type: "number",
      default: "54",
      description: "Frame of the camera flash; the count runs up to it. Length is this plus 22.",
    },
    {
      name: "accent",
      type: "string",
      description: "Colour of the small marker dot.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage colour; pass 'transparent' to layer over other footage.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Hanken Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "300",
      description: "Weight of the figure.",
    },
    {
      name: "shadow",
      type: "boolean",
      default: "true",
      description: "Hard drop shadow behind the figure once the flash fires.",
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
      description: "Playback speed multiplier; 1 is the designed pace.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark.",
    },
  ]}
/>