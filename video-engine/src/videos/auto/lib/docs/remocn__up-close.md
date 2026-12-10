## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { UpClose } from "../lib/remocn/remocn/up-close";

const UpCloseScene = () => (
  <UpClose
    src="/shots/product.png"
    close="Up close, it’s code."
    wide="From here, it’s your launch."
    focus={{ x: 0.58, y: 0.52 }}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="UpClose"
    component={UpCloseScene}
    durationInFrames={250}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The image fills the frame zoomed in on the `focus` point under the `close` caption. It then pulls back into a framed shot and the `wide` caption writes in while the first caption lifts. Pass your own image through `src` and tune `zoom` and `focus`; the default is a `staticFile` image from the Remocn repo. The timeline scales with the composition length, and it ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "close",
      type: "string",
      default: "\"Up close, it’s code.\"",
      description: "Caption shown while zoomed in.",
    },
    {
      name: "wide",
      type: "string",
      default: "\"From here, it’s your launch.\"",
      description: "Caption shown after pulling back.",
    },
    {
      name: "src",
      type: "string",
      description: "Image URL. Defaults to a repo-only file.",
    },
    {
      name: "aspect",
      type: "number",
      default: "1200 / 630",
      description: "Aspect ratio of the image.",
    },
    {
      name: "focus",
      type: "{ x: number; y: number }",
      default: "{ x: 0.58, y: 0.52 }",
      description: "Point of interest as fractions of width and height, 0 to 1.",
    },
    {
      name: "zoom",
      type: "number",
      default: "3",
      description: "Initial zoom factor on the focus point.",
    },
    {
      name: "readoutLabel",
      type: "string",
      default: "\"Zoom\"",
      description: "Label above the zoom readout.",
    },
    {
      name: "pullAt",
      type: "number",
      default: "44",
      description: "Frame the shot pulls back from the close-up, at the default 125-frame length.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color for the zoom readout. Defaults depend on theme.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid background. Use 'transparent' to drop the ground.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Onest\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      description: "Color scheme. Ships light and dark.",
    },
  ]}
/>