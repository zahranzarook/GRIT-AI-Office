## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PhraseListBridge } from "../lib/remocn/remocn/phrase-list-bridge";

const PhraseListBridgeScene = () => (
  <PhraseListBridge
    left="Pick from"
    right="ready-made scenes"
    items={["Hero intro", "Feature tour", "Pricing beat", "Closing card"]}
    pickedIndex={1}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="PhraseListBridge"
    component={PhraseListBridgeScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The `left` and `right` phrases appear as one line, then split apart as a floating panel deals in your `items` between them. A highlight steps down to the row at `pickedIndex`, which turns accent-colored with a check while the other rows fall away, and the panel closes into a chip that bridges the two phrases. Pass `left`, `right`, up to eight `items`, and `pickedIndex`; the default items are Remocn component names. It ships light and dark, each over a gradient ground.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "left",
      type: "string",
      default: "\"Browse through\"",
      description: "Text on the left of the final line.",
    },
    {
      name: "right",
      type: "string",
      default: "\"ready-made scenes\"",
      description: "Text on the right of the final line.",
    },
    {
      name: "items",
      type: "string[]",
      description: "List rows shown in the panel; only the first eight are used.",
    },
    {
      name: "pickedIndex",
      type: "number",
      default: "2",
      description: "Zero-based index of the row that gets picked.",
    },
    {
      name: "searchLabel",
      type: "string",
      default: "\"Search scenes\"",
      description: "Placeholder text in the panel's search field.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the picked row and the final chip.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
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
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between words of the phrase as they rise in.",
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
      description: "Light or dark palette.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Gradient shader preset id for the background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the gradient shader parameters.",
    },
  ]}
/>