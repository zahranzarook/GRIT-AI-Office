## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PhotoFillType } from "../lib/remocn/remocn/photo-fill-type";

const PhotoFillTypeScene = () => (
  <PhotoFillType title="Dusk" caption="Not a photograph. Every pixel is code." src={staticFile("shots/dusk.jpg")} />
);

export const RemotionRoot = () => (
  <Composition
    id="PhotoFillType"
    component={PhotoFillTypeScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The word sits as a cutout with the image visible through its letters, then expands until the image fills the frame and a caption fades in. Pass `title` and `caption`, and `src` with your own image to replace the built-in generated landscape; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"Dusk\"",
      description: "The word cut out of the stage. Short and wide reads best (3–5 letters).",
      description: "Word cut out of the stage; shows the image inside",
    },
    {
      name: "caption",
      type: "string",
      default: "\"Not a photograph. Every pixel is code.\"",
      description: "Small line that lands once the image fills the frame.",
      description: "Line that fades in after the image fills the frame",
    },
    {
      name: "src",
      type: "string",
      description: "Image seen through the letters. Defaults to a generated dusk landscape.",
      description: "Image shown through the word; defaults to a generated landscape",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color (any valid CSS color)",
    },
    {
      name: "ink",
      type: "string",
      description: "Caption color; white over the image by default.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Barlow Condensed\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "expandAt",
      type: "number",
      default: "72",
      description: "Frame the letters start filling with the image and the word opens to full bleed.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between letters filling, center letters first.",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark palettes",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier",
    },
  ]}
/>