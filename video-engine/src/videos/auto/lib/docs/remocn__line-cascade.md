## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LineCascade } from "../lib/remocn/remocn/line-cascade";

const LineCascadeScene = () => (
  <LineCascade value="240" caption="launch films rendered with remocn today" />
);

export const RemotionRoot = () => (
  <Composition
    id="LineCascade"
    component={LineCascadeScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Gradient lines rain down and land as flutes on a floor, drawing the figure's strokes until they snap into the solid numeral and a caption rises beneath. Pass `value` (digits plus a few symbols such as `.`, `+`, `%` and `k`) and `caption`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"240\"",
      description: "Figure to draw, digits plus a few symbols such as dot, plus and percent.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"launch films rendered with remocn today\"",
      description: "Small line of text that rises under the figure.",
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
      default: "\"Hanken Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the caption.",
    },
    {
      name: "lineSpacing",
      type: "number",
      default: "6.5",
      description: "Distance between the falling lines, in pixels at 720p; smaller packs the figure denser.",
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