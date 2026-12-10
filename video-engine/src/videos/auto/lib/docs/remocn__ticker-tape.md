## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TickerTape } from "../lib/remocn/remocn/ticker-tape";

const TickerTapeScene = () => (
  <TickerTape symbol="RMCN" price="128.40" change={12.4} name="remocn" />
);

export const RemotionRoot = () => (
  <Composition
    id="TickerTape"
    component={TickerTapeScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Seven bands of quotes run at speed in alternating directions, then brake until the middle band stops on the hero symbol. The side bands clear away and the hero quote scales into a poster with price and move. Pass `symbol`, `price`, `change`, `symbols` and `name`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "symbol",
      type: "string",
      default: "\"RMCN\"",
      description: "Hero symbol the middle band stops on.",
    },
    {
      name: "price",
      type: "string",
      default: "\"128.40\"",
      description: "Hero price, shown as typed.",
    },
    {
      name: "change",
      type: "number",
      default: "12.4",
      description: "Hero move in percent; negative reads as a down move.",
    },
    {
      name: "symbols",
      type: "string[]",
      default: "SYMBOLS",
      description: "Other fictional symbols that fill the bands.",
    },
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Product name under the poster; Remocn renders the real logo.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "React node that replaces the logo or name under the poster.",
    },
    {
      name: "label",
      type: "string",
      default: "\"MARKET CLOSE\"",
      description: "Status next to the name under the poster.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for highlights and small marks.",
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
      default: "\"Oswald\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "blur",
      type: "number",
      default: "1",
      description: "Strength of the motion smear on the running bands; 0 turns it off.",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color theme, \"dark\" or \"light\".",
    },
  ]}
/>