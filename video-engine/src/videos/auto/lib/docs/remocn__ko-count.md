## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { KoCount } from "../lib/remocn/remocn/ko-count";

const KoCountScene = () => <KoCount word="Shipped" subline="The old workflow did not get up." />;

export const RemotionRoot = () => (
  <Composition
    id="KoCount"
    component={KoCountScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Numerals one to ten hard-cut in with tightening gaps, each as a different crop and tilt, then the word slams in from large with a short knockout flash and shake. A serif subline wipes in and the logo rises. Pass `word`, `subline` and `label` to make it yours; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"Knockout\"",
      description: "The full-frame word that slams in after the count.",
    },
    {
      name: "subline",
      type: "string",
      default: "\"The old workflow did not get up.\"",
      description: "Serif italic line that wipes in under the word.",
    },
    {
      name: "label",
      type: "string",
      default: "\"The count\"",
      description: "Small label next to the count, bottom left.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "hold",
      type: "number",
      default: "8",
      description: "Frames the count holds on ten before the word slams in.",
    },
    {
      name: "shake",
      type: "number",
      default: "1",
      description: "Strength of the camera kick on each hit; 0 holds the frame still.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the count ticks.",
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
      default: "\"Big Shoulders\"",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark ground; ships both.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
  ]}
/>