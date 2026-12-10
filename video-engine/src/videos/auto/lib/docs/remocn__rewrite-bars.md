## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RewriteBars } from "../lib/remocn/remocn/rewrite-bars";

const RewriteBarsScene = () => (
  <RewriteBars headlines={["Scenes you copy.", "Captions that follow the voice.", "Rendered from code."]} highlight="rendered from code" />
);

export const RemotionRoot = () => (
  <Composition
    id="RewriteBars"
    component={RewriteBarsScene}
    durationInFrames={380}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Bars sweep over the current headline, collapse, and reflow it into the next one, with a small eyebrow label above each. Pass `headlines`, `eyebrows` and the `highlight` phrase; it ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "headlines",
      type: "string[]",
      description: "Headlines in order; bars rewrite each into the next.",
    },
    {
      name: "eyebrows",
      type: "string[]",
      description: "Small label above each headline.",
    },
    {
      name: "highlight",
      type: "string",
      default: "\"rendered from code\"",
      description: "Phrase tinted with the accent colour.",
    },
    {
      name: "align",
      type: "\"center\" | \"left\"",
      default: "\"center\"",
      description: "Text alignment of the headline block.",
    },
    {
      name: "hold",
      type: "number",
      default: "20",
      description: "Frames the text holds before the next beat.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between lines as the bars sweep a headline in and out.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the headlines.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour (any CSS colour).",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Overrides the theme background colour.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Figtree\"",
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
      description: "Playback multiplier; above 1 plays faster.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Colour scheme; ships light and dark.",
    },
  ]}
/>