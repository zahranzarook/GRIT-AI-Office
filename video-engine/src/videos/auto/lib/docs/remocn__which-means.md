In Remotion, Which Means shows a feature tag followed by a chain of consequences, each introduced by a hinge phrase such as which means. Use it for a feature beat that turns one capability into a chain of benefits.

## Good to know

- Length: 143 frames of motion at 30 fps (286 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads Geologica itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { WhichMeans } from "../lib/remocn/remocn/which-means";

const WhichMeansScene = () => (
  <WhichMeans name="Live preview" label="New" steps={["Every edit shows up as you type,", "the first render is the one you ship."]} />
);

export const RemotionRoot = () => (
  <Composition
    id="WhichMeans"
    component={WhichMeansScene}
    durationInFrames={380}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A labeled feature name appears, then the hinge phrase and each step in `steps` unfold as a chain of consequences. Pass `name`, `label`, `steps` and `hinge` to describe your own feature. It ships in light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "name",
      type: "string",
      default: "\"Live preview\"",
      description: "Feature name shown as the headline.",
    },
    {
      name: "label",
      type: "string",
      default: "\"New\"",
      description: "Small tag shown next to the name.",
    },
    {
      name: "steps",
      type: "string[]",
      default: "DEFAULT_STEPS",
      description: "Consequence lines revealed in order.",
    },
    {
      name: "hinge",
      type: "string",
      default: "\"which means\"",
      description: "Connector phrase shown between steps.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between words as a step is written.",
    },
    {
      name: "hold",
      type: "number",
      default: "76",
      description: "Frames the last step holds before the end.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color override; falls back to the theme accent.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background color override; falls back to the theme background.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geologica\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      description: "Ships light and dark; picks the palette.",
    },
  ]}
/>