## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SpineTurn } from "../lib/remocn/remocn/spine-turn";

const SpineTurnScene = () => <SpineTurn titles={["Kickoff", "Deep dive", "Wrap-up"]} hold={26} />;

export const RemotionRoot = () => (
  <Composition
    id="SpineTurn"
    component={SpineTurnScene}
    durationInFrames={340}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each title rises in large over a hairline rule, holds, then rotates 90 degrees and shrinks into a spine at the bottom while the next title enters. The last title stays large. Pass `titles` and `hold`; `accent` and `background` override the colors, and it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "titles",
      type: "string[]",
      default: "[\"Kickoff\", \"Deep dive\", \"Wrap-up\"]",
      description: "Titles in order; each turns into a spine except the last.",
    },
    {
      name: "hold",
      type: "number",
      default: "26",
      description: "Frames each title holds before it turns.",
    },
    {
      name: "turn",
      type: "number",
      default: "26",
      description: "Frames for a title to turn onto its spine.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the titles.",
    },
    {
      name: "accent",
      type: "string",
      description: "Hero title color. Defaults to the theme accent.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage color. Use \"transparent\" to composite over other layers.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"IBM Plex Sans\"",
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
      description: "Playback speed multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark ground; ships both.",
    },
  ]}
/>