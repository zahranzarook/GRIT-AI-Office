## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { CardCreate } from "../lib/remocn/remocn/card-create";

const CardCreateScene = () => (
  <CardCreate holder="Alex Rivera" last4="9034" accent="#3B5BFD" />
);

export const RemotionRoot = () => (
  <Composition
    id="CardCreate"
    component={CardCreateScene}
    durationInFrames={740}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A phone slot prints a new card, a cursor taps through finish swatches, the holder name is engraved, the card flips and its full number scrambles into view, then it joins the wallet stack with a toast. Five caption lines beside the phone mark each beat. Pass `holder`, `last4`, `colors` with matching `finishes`, and `lines` to make it yours. The `theme` prop ships light and dark.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "holder",
      type: "string",
      default: "\"Maya Chen\"",
      description: "Name engraved on the new card.",
    },
    {
      name: "last4",
      type: "string",
      default: "\"4821\"",
      description: "Last four digits of the card number.",
    },
    {
      name: "colors",
      type: "string[]",
      description: "Swatch colors. The card prints in the first, then taps through the next three.",
    },
    {
      name: "finishes",
      type: "string[]",
      description: "Finish names matching each swatch color, in the same order.",
    },
    {
      name: "brand",
      type: "string",
      default: "\"fernway\"",
      description: "Wordmark printed on the cards and in the wallet header.",
    },
    {
      name: "ctaLabel",
      type: "string",
      default: "\"Add to wallet\"",
      description: "Button under the new card.",
    },
    {
      name: "toastLabel",
      type: "string",
      default: "\"Card ready to use\"",
      description: "Toast shown once the card is in the wallet.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for taps, highlights and buttons.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color of the lines beside the phone; overrides the theme ink.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Hanken Grotesk\"",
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
      type: "\"light\" | \"dark\"",
      default: "\"dark\"",
      description: "Light or dark phone and background styling.",
    },
    {
      name: "lines",
      type: "[string, string, string, string, string]",
      description: "Five caption lines beside the phone, one per beat.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Preset id for the shader background.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the shader background parameters.",
    },
  ]}
/>