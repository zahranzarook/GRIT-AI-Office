In Remotion, Tagline Justify springs a closing tagline in word by word and sets it as a tidy justified block, with one word in a gradient serif italic and a logo below. Use it for the last line of a launch video, locked up like a poster.

## Good to know

- Length: 112 frames of motion at 30 fps (224 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads Instrument Serif, Inter Tight and Manrope itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TaglineJustify } from "../lib/remocn/remocn/tagline-justify";

const TaglineJustifyScene = () => (
  <TaglineJustify
    text="Your launch deserves a film as good as the product."
    highlight="film"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="TaglineJustify"
    component={TaglineJustifyScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Words spring in one after another and the line breaks stretch and scale so every line fills the same width, like a justified column. The `highlight` word is set in serif italic and fills with a gradient, then a hairline and a logo land beneath. The default logo is the Remocn wordmark, so pass your own `logo`. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "words",
      type: "string[]",
      description: "Pre-split words; overrides text when given.",
    },
    {
      name: "text",
      type: "string",
      default: "\"Your launch deserves a film as good as the product.\"",
      description: "Tagline to justify; it is split on spaces.",
    },
    {
      name: "highlight",
      type: "string",
      default: "\"film\"",
      description: "Word set in gradient serif italic.",
    },
    {
      name: "stagger",
      type: "number",
      default: "6",
      description: "Frames between words landing.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Logo node under the block; defaults to the Remocn wordmark.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the short accent segment on the hairline.",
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
      default: "\"Inter Tight\"",
      description: "Typeface for the copy; the highlight word stays in the serif. Load the font in your project first.",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>