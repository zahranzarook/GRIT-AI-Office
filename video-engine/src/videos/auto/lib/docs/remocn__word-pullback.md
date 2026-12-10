In Remotion, Word Pullback opens on one giant word and pulls the camera back to reveal the full sentence, such as The cinematic toolkit for every launch. Use it as an opener that starts close and zooms out.

## Good to know

- Length: 96 frames of motion at 30 fps (192 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `gsh`, `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads Instrument Serif, Inter Tight and Manrope itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.
- Set `background` to a solid color to replace the shader ground.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { WordPullback } from "../lib/remocn/remocn/word-pullback";

const WordPullbackScene = () => (
  <WordPullback before="The" accentWord="cinematic" after="toolkit for every launch" />
);

export const RemotionRoot = () => (
  <Composition
    id="WordPullback"
    component={WordPullbackScene}
    durationInFrames={264}
    fps={60}
    width={1280}
    height={720}
  />
);
```

One big word is typed, then the camera pulls back in two moves to reveal the surrounding sentence and a logo before a gradient floods the frame. Pass `before`, `accentWord` and `after`; it ships light and dark.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "before",
      type: "string",
      default: "\"The\"",
      description: "Text before the accent word.",
    },
    {
      name: "accentWord",
      type: "string",
      default: "\"cinematic\"",
      description: "Word shown huge first, set in serif.",
    },
    {
      name: "after",
      type: "string",
      default: "\"toolkit for every launch\"",
      description: "Text after the accent word.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "300",
      description: "Weight of the line around the accent word.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between words as the rest of the line rises.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent colour (any CSS colour).",
    },
    {
      name: "ink",
      type: "string",
      description: "Text colour (any CSS colour).",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Inter Tight\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Colour scheme; ships light and dark.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Gradient preset used for the backdrop.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the gradient preset parameters.",
    },
  ]}
/>