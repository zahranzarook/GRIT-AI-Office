## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ButtonToCard } from "../lib/remocn/remocn/button-to-card";

const ButtonToCardScene = () => (
  <ButtonToCard
    buttonLabel="Add a product"
    name="Linen throw"
    price="$72.00"
    storeName="Hearth & Co"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ButtonToCard"
    component={ButtonToCardScene}
    durationInFrames={324}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A pill button presses and morphs into a product form that types the name and price. A cursor drags an image into the media slot, saves, and the card shrinks into a row of product tiles with a store header and a Live status. Pass `buttonLabel`, `name`, `price`, `others` (the other tiles), `storeName`, and your own `images`, because the default images use `staticFile(...)` paths that only exist in the Remocn repo. The `theme` prop ships dark and light.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light card and background styling.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#f2552c\"",
      description: "Accent color for the button and status highlights.",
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
      name: "buttonLabel",
      type: "string",
      default: "\"Add an item\"",
      description: "Text on the starting pill button.",
    },
    {
      name: "name",
      type: "string",
      default: "\"Ceramic pitcher\"",
      description: "Name typed into the new product card.",
    },
    {
      name: "price",
      type: "string",
      default: "\"$48.00\"",
      description: "Price typed into the new product card, with currency symbol.",
    },
    {
      name: "images",
      type: "string[]",
      description: "Product image URLs: the new item's image first, then the others.",
    },
    {
      name: "others",
      type: "{ name: string; price: string }[]",
      description: "Other products shown beside the new one, as name and price pairs.",
    },
    {
      name: "storeName",
      type: "string",
      default: "\"Studio Goods\"",
      description: "Store name shown in the header and catalogue title.",
    },
    {
      name: "formTitle",
      type: "string",
      default: "\"New product\"",
      description: "Heading of the new-product form.",
    },
    {
      name: "saveLabel",
      type: "string",
      default: "\"Add to store\"",
      description: "Label of the primary button that saves the product.",
    },
    {
      name: "dropLabel",
      type: "string",
      default: "\"Drop an image here\"",
      description: "Prompt in the empty image slot.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Preset id for the shader background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the shader background parameters.",
    },
  ]}
/>