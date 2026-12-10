## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PriceSlate } from "../lib/remocn/remocn/price-slate";

const PriceSlateScene = () => <PriceSlate price="$0" was="$29" lead="From" note="per seat, billed yearly" />;

export const RemotionRoot = () => (
  <Composition
    id="PriceSlate"
    component={PriceSlateScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A serif lead-in and the old price reel in; a line strikes the old price through, then it shrinks, greys out and slides aside while the new price spins in on digit reels and a gradient sweeps across it. A note and an availability line rise in last. Pass `price`, `was`, `lead`, `note`, `availability` and `product`; use `name` or `logo` for the mark at the top. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "price",
      type: "string",
      default: "\"$0\"",
      description: "The new price, set huge. Digits roll in on reels.",
    },
    {
      name: "was",
      type: "string",
      default: "\"$29\"",
      description: "The old price, shown first, struck through, then set aside.",
    },
    {
      name: "lead",
      type: "string",
      default: "\"From\"",
      description: "Serif italic lead-in before the prices.",
    },
    {
      name: "note",
      type: "string",
      default: "\"per seat · billed yearly\"",
      description: "Small line under the price.",
    },
    {
      name: "availability",
      type: "string",
      default: "\"Available today\"",
      description: "Availability line at the foot of the slate.",
    },
    {
      name: "product",
      type: "string",
      default: "\"Pro\"",
      description: "Product name after the logo at the top; empty hides it.",
    },
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Brand at the top; \"remocn\" renders the real logo.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the logo / name at the top.",
    },
    {
      name: "reelLength",
      type: "number",
      default: "24",
      description: "Frames for the new price's reels to spin and land.",
    },
    {
      name: "turns",
      type: "number",
      default: "13",
      description: "Digits each reel of the new price spins through before landing.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color of the sweep.",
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
      default: "\"Hanken Grotesk\"",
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
      description: "Playback multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>