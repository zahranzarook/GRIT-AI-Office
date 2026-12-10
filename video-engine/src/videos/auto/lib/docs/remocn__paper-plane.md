## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PaperPlane } from "../lib/remocn/remocn/paper-plane";

const PaperPlaneScene = () => (
  <PaperPlane
    steps={["Write", "Render", "Launch"]}
    url="remocn.dev"
    accent="#3B5BFD"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="PaperPlane"
    component={PaperPlaneScene}
    durationInFrames={440}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A paper plane loops along a dotted flight path past three labelled stops, heads for the wordmark and lands as its full stop, then `url` appears beneath. Pass `steps` (three labels), `url` and `logo`. The theme prop defaults to light paper and also ships dark.

<PropsTable title="Props"
  rows={[
    {
      name: "steps",
      type: "[string, string, string]",
      default: "[\"Write\", \"Render\", \"Launch\"]",
      description: "The three stops the plane passes; the last labels the landing.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn.dev logo; the plane lands as a full stop after it.",
    },
    {
      name: "url",
      type: "string",
      default: "\"remocn.dev\"",
      description: "Shown under the lockup after the plane lands.",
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
      default: "\"Fraunces\"",
      description: "Typeface for the step words. Load the font in your project first.",
    },
    {
      name: "land",
      type: "number",
      default: "184",
      description: "Frame the plane touches down; the flight stretches or tightens to fit.",
    },
    {
      name: "trail",
      type: "boolean",
      default: "true",
      description: "Draws the dashed trail behind the plane.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
    {
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Light paper (default) or dark.",
    },
  ]}
/>