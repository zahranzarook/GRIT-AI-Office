## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { IpoOpen } from "../lib/remocn/remocn/ipo-open";

const IpoOpenScene = () => <IpoOpen symbol="RMCN" ipoPrice={18} openPrice={42.6} label="Listed today" />;

export const RemotionRoot = () => (
  <Composition
    id="IpoOpen"
    component={IpoOpenScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A mono line and a huge ticker symbol rise in with the IPO price underneath; on the bell a two-frame flash cuts in, the corner clock flips to the open time and a shockwave line tears across. The opening price then races up on rolling digit reels, a percent-up chip counts with it, and a sunrise gradient climbs behind. Pass `symbol`, `ipoPrice`, `openPrice` and `label`; use `name` or `logo` for the corner bug. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "symbol",
      type: "string",
      default: "\"RMCN\"",
      description: "Ticker symbol, set huge. Fictional, 1–5 capital letters reads best.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Listed today\"",
      description: "Small mono line above the symbol.",
    },
    {
      name: "ipoPrice",
      type: "number",
      default: "18",
      description: "The IPO price the opening print starts from.",
    },
    {
      name: "openPrice",
      type: "number",
      default: "42.6",
      description: "The first trade the price races to.",
    },
    {
      name: "openTime",
      type: "string",
      default: "\"09:30\"",
      description: "Clock in the corner; ticks over to this on the bell.",
    },
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Brand in the corner bug; \"remocn\" renders the real logo.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the logo / name in the corner bug.",
    },
    {
      name: "priceTag",
      type: "string",
      default: "\"IPO price\"",
      description: "Tag in the chip before the bell.",
    },
    {
      name: "countLength",
      type: "number",
      default: "50",
      description: "Frames the opening print takes to race to the open price.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the gradient and chip.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill under the sunrise glow; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Schibsted Grotesk\"",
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