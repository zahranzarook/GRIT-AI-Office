## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ScissorsCut } from "../lib/remocn/remocn/scissors-cut";

const ScissorsCutScene = () => (
  <ScissorsCut before="Ship " cut="next quarter" after="." replacement="now" />
);

export const RemotionRoot = () => (
  <Composition
    id="ScissorsCut"
    component={ScissorsCutScene}
    durationInFrames={500}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A line appears, a dashed outline traces the `cut` phrase and a pair of scissors snips along it. The cut piece falls away, the line reflows, and the `replacement` slides into the gap. Pass `before`, `cut`, `after` and `replacement`. It takes a `theme` prop and ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "before",
      type: "string",
      default: "\"Launch \"",
      description: "Text before the cut-out. Keep the trailing space.",
    },
    {
      name: "cut",
      type: "string",
      default: "\"next month\"",
      description: "The words the scissors cut out.",
    },
    {
      name: "after",
      type: "string",
      default: "\".\"",
      description: "Text after the cut-out.",
    },
    {
      name: "replacement",
      type: "string",
      default: "\"today\"",
      description: "What slides into the gap.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "300",
      description: "Weight of the line.",
    },
    {
      name: "stagger",
      type: "number",
      default: "1.5",
      description: "Frames between letters as they fade in.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Scissor handles and the replacement word.",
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
      default: "\"Onest\"",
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
      description: "Light or dark ground; the component ships both.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>