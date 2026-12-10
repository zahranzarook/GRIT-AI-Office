## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LedTicker } from "../lib/remocn/remocn/led-ticker";

const LedTickerScene = () => (
  <LedTicker text="remocn is live" highlightWord="live" />
);

export const RemotionRoot = () => (
  <Composition
    id="LedTicker"
    component={LedTickerScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Text scrolls in from the right across a grid of LED dots with a short trailing glow, locks centered, and the `highlightWord` flashes through a warm-to-accent gradient. Pass `text` and `highlightWord`; the dot font covers A to Z, digits and common punctuation, and text is drawn in uppercase. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      default: "\"remocn is live\"",
      description: "The line to scroll. Shown in uppercase on the dot matrix.",
    },
    {
      name: "highlightWord",
      type: "string",
      default: "\"live\"",
      description: "Word that flashes in the gradient at the end.",
    },
    {
      name: "scroll",
      type: "number",
      default: "54",
      description: "Frames the line takes to scroll in and settle.",
    },
    {
      name: "dotSize",
      type: "number",
      default: "0.45",
      description: "Radius of a lit dot as a share of the grid pitch.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Last color of the highlight gradient.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships dark and light.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>