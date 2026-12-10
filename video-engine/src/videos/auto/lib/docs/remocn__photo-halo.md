## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PhotoHalo } from "../lib/remocn/remocn/photo-halo";

const PhotoHaloScene = () => (
  <PhotoHalo
    words={["Launch", "films", "for", "everything", "you", "ship"]}
    accentWord={3}
    images={["https://example.com/a.jpg", "https://example.com/b.jpg"]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="PhotoHalo"
    component={PhotoHaloScene}
    durationInFrames={276}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A line of words appears while photo cards pop around it, then the text drops away and the photos converge into a row of circular thumbnails with the logo landing beside them. Pass `words`, `accentWord` for the highlighted word, and `images` as URLs (the default photos only exist in the Remocn repo). Ships light and dark.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "words",
      type: "string[]",
      default: "DEFAULT_WORDS",
      description: "Headline words shown before the photos converge.",
    },
    {
      name: "accentWord",
      type: "number",
      default: "3",
      description: "Index of the word drawn in the accent colour.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between headline words as they rise.",
    },
    {
      name: "images",
      type: "string[]",
      description: "Photo URLs; falls back to Remocn's demo photos when empty.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette and ground.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage fill colour; overrides the theme background.",
    },
    {
      name: "ink",
      type: "string",
      description: "Headline text colour.",
    },
    {
      name: "accent",
      type: "string",
      description: "Colour of the accent word; overrides the theme accent.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Inter Tight\"",
      description: "Typeface for the headline. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      name: "blooms",
      type: "string[]",
      description: "Colours for the shader ground's light blooms.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Shader preset id for the gradients.sh background ground.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Custom shader parameters for the ground, used instead of the theme default.",
    },
  ]}
/>