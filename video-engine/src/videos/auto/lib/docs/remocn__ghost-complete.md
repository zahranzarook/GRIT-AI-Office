## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { GhostComplete } from "../lib/remocn/remocn/ghost-complete";

const GhostCompleteScene = () => (
  <GhostComplete
    title="Launch notes"
    typed="Ship the"
    suggestions={["launch video", "\nbefore lunch."]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="GhostComplete"
    component={GhostCompleteScene}
    durationInFrames={270}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A card titled `title` types the `typed` text, then each entry in `suggestions` appears as grey ghost text and fills in with a Tab press. A suggestion starting with a newline continues on a second line. Pass your own `typed` text and `suggestions`; it ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"Launch notes\"",
      description: "Title in the editor card header.",
    },
    {
      name: "typed",
      type: "string",
      default: "\"Ship the\"",
      description: "Text typed before the first suggestion.",
    },
    {
      name: "suggestions",
      type: "string[]",
      default: "[\"launch video\", \"\\nbefore lunch.\"]",
      description: "Ghost suggestions accepted in order. A leading newline starts a new line.",
    },
    {
      name: "keepLastFill",
      type: "boolean",
      default: "true",
      description: "Keep the last accepted suggestion in the fill color.",
    },
    {
      name: "showLogo",
      type: "boolean",
      default: "true",
      description: "Show the built-in wordmark.",
    },
    {
      name: "keyLabel",
      type: "string",
      default: "\"Tab\"",
      description: "Label of the key pressed to accept a suggestion.",
    },
    {
      name: "hintLabel",
      type: "string",
      default: "\"to accept\"",
      description: "Text shown next to the key.",
    },
    {
      name: "hold",
      type: "number",
      default: "16",
      description: "Frames a ghost suggestion waits before it is accepted.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships light and dark.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Shader preset id for the animated background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Partial shader parameters that override the ground preset.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geist\"",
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
      name: "accent",
      type: "string",
      description: "Declared but not used by the current source.",
    },
  ]}
/>