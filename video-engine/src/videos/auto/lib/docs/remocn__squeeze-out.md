In Remotion, Squeeze Out sets a headline in narrow, condensed type that comes out line by line and then relaxes to its full width, like a fresh print pressed out of a machine. Use it for a headline that should feel pressed, then settled.

## Good to know

- Length: 64 frames of motion at 30 fps (128 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `frame-rate`. The shadcn CLI copies the source into your project.
- Font: loads Anton itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SqueezeOut } from "../lib/remocn/remocn/squeeze-out";

const SqueezeOutScene = () => (
  <SqueezeOut text="Freshly pressed frames." highlight="frames" />
);

export const RemotionRoot = () => (
  <Composition
    id="SqueezeOut"
    component={SqueezeOutScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each glyph leaves its line as a narrow squeezed shape and relaxes into full width, with lines starting in overlap from top to bottom. The text is balanced across up to five lines automatically. Pass `text`, and `highlight` with words to set in the accent color. It takes a `theme` prop and ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      default: "\"Freshly pressed frames.\"",
      description: "The line to squeeze out; wraps across up to five lines.",
    },
    {
      name: "highlight",
      type: "string",
      default: "\"\"",
      description: "Space-separated words to set in the accent color.",
    },
    {
      name: "squeeze",
      type: "number",
      default: "0.26",
      description: "Width a letter leaves the nozzle at, as a share of its full width.",
    },
    {
      name: "relax",
      type: "number",
      default: "30",
      description: "Frames for a squeezed letter to relax to full width.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of highlighted words; defaults to the theme ink.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Override the background color; use \"transparent\" to composite over your own.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Anton\"",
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
      description: "Light or dark ground; the component ships both.",
    },
  ]}
/>