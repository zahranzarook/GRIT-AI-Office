## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RippleMark } from "../lib/remocn/remocn/ripple-mark";

const RippleMarkScene = () => (
  <RippleMark
    name="remocn"
    accent="#3B5BFD"
    theme="dark"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="RippleMark"
    component={RippleMarkScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A field of dots ripples outward from the centre and the dots inside the R mark light up in the accent colour, then the camera pans and the name letters appear beside the mark. Pass `name` (Remocn is set as the real logo) or your own `logo` path. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "logo",
      type: "string | string[]",
      description: "SVG path or paths of the mark; defaults to the R.",
    },
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Name set after the mark; Remocn is set as the real logo.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour for the mark and highlights; any CSS colour.",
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
      default: "\"Manrope\"",
      description: "Typeface for the name. Load the font in your project first.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2.5",
      description: "Frames between the name's letters as they slide in.",
    },
    {
      name: "density",
      type: "number",
      default: "80",
      description: "Rows of dots across the frame height; higher is finer.",
    },
    {
      name: "scale",
      type: "number",
      default: "1",
      description: "Size of the mark and name around the frame's center; the dot field still fills the frame.",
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
      description: "Dark or light palette and ground.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
  ]}
/>