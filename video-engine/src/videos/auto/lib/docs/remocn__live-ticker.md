## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LiveTicker } from "../lib/remocn/remocn/live-ticker";

const LiveTickerScene = () => (
  <LiveTicker
    value={12480312}
    unit="renders"
    kicker="Live"
    feed={["Lumen", "Kite", "Orbit"]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="LiveTicker"
    component={LiveTickerScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A large comma-separated counter rises into place with its columns already ticking, while dots and small pills slide in from both edges and get swallowed by the number, each giving it a bump. The streams then dry up, the columns brake and settle on `value`, and a label with a unit word and the product name rises beneath. Pass `value`, `unit`, `name`, `kicker` and `feed`. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "12480312",
      description: "Where the counter lands and freezes.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"renders\"",
      description: "Serif italic word under the frozen number.",
    },
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Product after \"on\"; \"remocn\" renders the real logo.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the logo / name in the label.",
    },
    {
      name: "kicker",
      type: "string",
      default: "\"Live\"",
      description: "Small caps tag above the number while it runs.",
    },
    {
      name: "feed",
      type: "string[]",
      description: "Customer names riding the transaction pills.",
    },
    {
      name: "connector",
      type: "string",
      default: "\"on\"",
      description: "Small word between the unit and the name.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "300",
      description: "Weight of the counter figures.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Colour of the highlighted figures and the small marker dots.",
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