## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PhotoCaret } from "../lib/remocn/remocn/photo-caret";

const PhotoCaretScene = () => (
  <PhotoCaret
    text="Your launch, / your name / on it."
    accentWord="it."
    src={staticFile("shots/hero.jpg")}
    images={[staticFile("shots/one.jpg"), staticFile("shots/two.jpg")]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="PhotoCaret"
    component={PhotoCaretScene}
    durationInFrames={252}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A caret hops from word to word as the headline types, with an image tile and floating photos popping in around it, and the accent word lands last. Pass `text` (use ' / ' for line breaks), `accentWord`, and your own `src` and `images` since the default photos only exist in the Remocn repo; it ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      default: "\"Your launch, / your name / on it.\"",
      description: "Headline; ' / ' marks line breaks",
    },
    {
      name: "accentWord",
      type: "string",
      default: "\"it.\"",
      description: "Word shown in the accent color; defaults to the last",
    },
    {
      name: "src",
      type: "string",
      description: "Main image tile next to the text; pass your own",
    },
    {
      name: "images",
      type: "string[]",
      description: "Floating photo URLs around the text; pass your own",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the accent word and caret",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color override",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Figtree\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "accentFont",
      type: "string",
      default: "\"Instrument Serif\"",
      description: "Italic typeface for the accent word. Load the font in your project first.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark palettes",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Gradient ground preset id",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Partial gradient parameters to tune the ground",
    },
    {
      name: "firstStep",
      type: "number",
      default: "12",
      description: "Frames before the second word; later steps speed up",
    },
    {
      name: "hold",
      type: "number",
      default: "45",
      description: "Frames on the finished line after the accent word lands, with a slow push.",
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
  ]}
/>