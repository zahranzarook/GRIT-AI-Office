## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { BracketFocus } from "../lib/remocn/remocn/bracket-focus";

const BracketFocusScene = () => <BracketFocus subject="1.8s" tag="Render time" />;

export const RemotionRoot = () => (
  <Composition
    id="BracketFocus"
    component={BracketFocusScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A dotted grid ripples in around a big value, and four viewfinder corner brackets fly in from the edges of the frame and snap tight around it with a springy settle. A tag chip and a size readout appear and the background dims around the focus. Pass `subject` and `tag`; `accent` colors the highlights. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "subject",
      type: "string",
      default: "\"1.8s\"",
      description: "The value framed by the brackets.",
    },
    {
      name: "tag",
      type: "string",
      default: "\"Render time\"",
      description: "Small chip text that names the value.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the subject.",
    },
    {
      name: "fly",
      type: "number",
      default: "22",
      description: "Frames the brackets take to fly in from the frame's edges.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the highlights.",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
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
  ]}
/>