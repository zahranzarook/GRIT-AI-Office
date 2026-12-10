## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { VersionHero } from "../lib/remocn/remocn/version-hero";

const VersionHeroScene = () => (
  <VersionHero version="2.0" name="remocn" label="Now available" />
);

export const RemotionRoot = () => (
  <Composition
    id="VersionHero"
    component={VersionHeroScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The numeral's slices stack up in 3D under a slow orbiting camera, dock into a solid object while a disc of light rises behind it, and a specular sweep crosses its faces. The label lands beneath. Pass `version`, `name` and `label`; `theme` picks brushed aluminium in dark or matte paper stock in light.

<PropsTable title="Props"
  rows={[
    {
      name: "version",
      type: "string",
      default: "\"2.0\"",
      description: "Release number rendered as the extruded object.",
    },
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Product name in the label under the numeral.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Now available\"",
      description: "Second half of the label.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "React node that replaces the label's name; the default is the Remocn logo.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Bricolage Grotesque\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "depth",
      type: "number",
      default: "0.2",
      description: "Extrusion depth of the numeral, as a share of its font size.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2.2",
      description: "Frames between slices as the stack docks.",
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
      description: "Dark is brushed aluminium, light is matte paper stock.",
    },
  ]}
/>