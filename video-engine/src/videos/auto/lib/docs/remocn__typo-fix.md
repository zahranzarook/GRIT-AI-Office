In Remotion, Typo Fix shows a misspelled word in a short sentence being noticed and corrected in place. Use it for a quick copy-edit demo that shows how easy a fix is.

## Good to know

- Length: 80 frames of motion at 30 fps (160 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads Onest itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TypoFix } from "../lib/remocn/remocn/typo-fix";

const TypoFixScene = () => (
  <TypoFix wrong="Lanuch" correct="Launch" after="day" />
);

export const RemotionRoot = () => (
  <Composition
    id="TypoFix"
    component={TypoFixScene}
    durationInFrames={232}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The `wrong` word appears in a short line, gets flagged, and is corrected to `correct` in place. Pass `wrong`, `correct` and surrounding `before` and `after` text. It ships in light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "wrong",
      type: "string",
      default: "\"Lanuch\"",
      description: "Misspelled word shown first.",
    },
    {
      name: "correct",
      type: "string",
      default: "\"Launch\"",
      description: "Correct spelling it becomes.",
    },
    {
      name: "before",
      type: "string",
      default: "\"\"",
      description: "Text before the word.",
    },
    {
      name: "after",
      type: "string",
      default: "\"day\"",
      description: "Text after the word.",
    },
    {
      name: "fixAt",
      type: "number",
      default: "44",
      description: "Frame the letters start hopping into their right places.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color override; falls back to the theme accent.",
    },
    {
      name: "errorColor",
      type: "string",
      description: "Color of the spell-check squiggle; overrides the theme.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill in place of the lit ground; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Onest\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      description: "Ships light and dark; picks the palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>