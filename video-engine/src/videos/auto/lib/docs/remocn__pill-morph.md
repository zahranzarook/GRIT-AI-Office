## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PillMorph } from "../lib/remocn/remocn/pill-morph";

const PillMorphScene = () => (
  <PillMorph
    name="Lumen"
    features={["Transitions", "Captions", "Backgrounds"]}
    src="/product-shot.jpg"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="PillMorph"
    component={PillMorphScene}
    durationInFrames={480}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A logo pill pops in and grows into a card showing a product clip, then collapses to a bar and splits into three feature pills before merging into an app tile with the name written below. Pass your own `logo` and `name`, the three `features`, and either a `src` image or `children` for the card. With no `src` or `children` it shows a built-in editor mock that uses a `staticFile` image from the Remocn repo. It ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "name",
      type: "string",
      default: "\"\"",
      description: "Product name shown in the pill and under the tile.",
    },
    {
      name: "features",
      type: "[string, string, string]",
      description: "Exactly three feature names for the split pills.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Brand mark node shown in the pill and the tile.",
    },
    {
      name: "src",
      type: "string",
      description: "Image shown inside the card. Replaces the built-in editor mock.",
    },
    {
      name: "children",
      type: "React.ReactNode",
      description: "Custom content shown inside the card. Takes priority over src.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"Launch day, in one take\"",
      description: "Caption over the preview in the built-in editor mock.",
    },
    {
      name: "radius",
      type: "number",
      default: "28",
      description: "Corner radius of the open card, in pixels at 720p.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color used inside the built-in editor.",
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
      default: "\"Figtree\"",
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
  ]}
/>