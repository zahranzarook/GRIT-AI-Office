## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ThemeFlip } from "../lib/remocn/remocn/theme-flip";

const ThemeFlipScene = () => (
  <ThemeFlip
    fromSrc="/screens/light.png"
    toSrc="/screens/dark.png"
    origin={{ x: 1340, y: 33 }}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ThemeFlip"
    component={ThemeFlipScene}
    durationInFrames={224}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The camera pushes in on a theme toggle, a cursor clicks it, and the new theme floods out from the click point across the window before the camera pulls back. With `reverse` it clicks again and flips back. Use the built-in mock, or pass `from` and `to` nodes, or `fromSrc` and `toSrc` images, with an `origin` in screenshot pixels. It has two looks built in, set by `startTheme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "from",
      type: "React.ReactNode",
      description: "Custom starting UI as a React node.",
    },
    {
      name: "to",
      type: "React.ReactNode",
      description: "Custom final UI as a React node.",
    },
    {
      name: "fromSrc",
      type: "string",
      description: "Starting screenshot URL.",
    },
    {
      name: "toSrc",
      type: "string",
      description: "Final screenshot URL.",
    },
    {
      name: "startTheme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Theme the built-in mock starts in.",
    },
    {
      name: "origin",
      type: "{ x: number; y: number }",
      description: "Click point and flood center in screenshot pixels.",
    },
    {
      name: "showToggle",
      type: "boolean",
      default: "true",
      description: "Draw a floating toggle at origin over custom content.",
    },
    {
      name: "showCursor",
      type: "boolean",
      default: "true",
      description: "Show the cursor that clicks the toggle.",
    },
    {
      name: "reverse",
      type: "boolean",
      default: "false",
      description: "Click again after a hold and flip back to the first theme.",
    },
    {
      name: "screenshotWidth",
      type: "number",
      default: "MOCK_W",
      description: "Natural width of the screenshot in pixels.",
    },
    {
      name: "screenshotHeight",
      type: "number",
      default: "MOCK_H",
      description: "Natural height of the screenshot in pixels.",
    },
    {
      name: "clickAt",
      type: "number",
      default: "36",
      description: "Frame the cursor clicks the toggle.",
    },
    {
      name: "brand",
      type: "string",
      default: "\"remocn\"",
      description: "Workspace name in the built-in mock's sidebar.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark in the built-in mock's sidebar.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color of the mock UI.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color of the theme label in tall frames; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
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
      name: "zoom",
      type: "number",
      default: "ZOOM",
      description: "Camera zoom on the toggle around the click. 1 means no push-in.",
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
  ]}
/>