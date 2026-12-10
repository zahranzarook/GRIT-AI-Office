## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { OutOfContext } from "../lib/remocn/remocn/out-of-context";

const OutOfContextScene = () => (
  <OutOfContext claim={"Stop making\nlaunch videos"} rest="by hand." />
);

export const RemotionRoot = () => (
  <Composition
    id="OutOfContext"
    component={OutOfContextScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The claim lines fly in, one drops out of alignment and is pulled across the frame, and the closing phrase arrives in the accent color. Pass `claim` (newlines split lines) and `rest` for the closing phrase; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "claim",
      type: "string",
      default: "\"Stop making\\nlaunch videos\"",
      description: "Setup lines; newlines split rows",
    },
    {
      name: "rest",
      type: "string",
      default: "\"by hand.\"",
      description: "Closing phrase shown in the accent color",
    },
    {
      name: "dropAt",
      type: "number",
      default: "40",
      description: "Frame the claim's full stop drops away.",
    },
    {
      name: "pullLen",
      type: "number",
      default: "40",
      description: "Frames of the pull-back that reveals the rest of the line.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color (any valid CSS color)",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Overrides the theme's stage color",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Outfit\"",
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
      description: "Playback speed multiplier",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark palettes",
    },
  ]}
/>