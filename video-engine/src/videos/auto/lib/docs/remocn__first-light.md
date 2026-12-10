## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FirstLight } from "../lib/remocn/remocn/first-light";

const FirstLightScene = () => (
  <FirstLight
    name="remocn"
    tagline="Every frame catches the light."
    speed={1}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="FirstLight"
    component={FirstLightScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A band of light climbs along a baseline, lighting the name as it passes, then settles and a tagline fades in below. Pass `name` and `tagline`; a name of Remocn is set as the real logo. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Name that the light sweeps across.",
    },
    {
      name: "tagline",
      type: "string",
      default: "\"Every frame catches the light.\"",
      description: "Line that fades in under the name.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Space Grotesk\"",
      description: "Typeface for a name other than remocn. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "rise",
      type: "number",
      default: "54",
      description: "Frames the name takes to climb through the horizon line.",
    },
    {
      name: "ticks",
      type: "boolean",
      default: "true",
      description: "Ruler ticks along the horizon line.",
    },
    {
      name: "accent",
      type: "string",
      description: "Colour of the light band.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage fill colour; overrides the theme background.",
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
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette and ground.",
    },
  ]}
/>