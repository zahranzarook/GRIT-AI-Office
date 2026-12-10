## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { GridToApp } from "../lib/remocn/remocn/grid-to-app";

const GridToAppScene = () => (
  <GridToApp storeName="Hearth & Co" pageTitle="Catalogue" accent="#ff6a2b" />
);

export const RemotionRoot = () => (
  <Composition
    id="GridToApp"
    component={GridToAppScene}
    durationInFrames={264}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Two rows of product tiles pull back into a store admin window with a sidebar, header and a product table. The product count rolls up, then the Publish button presses and flips to Store live. Pass `storeName`, `pageTitle`, `products` (name and price) and your own `images`, because the default images use `staticFile(...)` paths that only exist in the Remocn repo. The `theme` prop ships dark and light.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light admin and background styling.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#ff6a2b\"",
      description: "Accent color for the Publish button and highlights.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "storeName",
      type: "string",
      default: "\"Studio Goods\"",
      description: "Store name shown at the top of the sidebar.",
    },
    {
      name: "pageTitle",
      type: "string",
      default: "\"Products\"",
      description: "Heading of the catalogue page.",
    },
    {
      name: "publishLabel",
      type: "string",
      default: "\"Publish\"",
      description: "Label of the top-bar button before the store goes live.",
    },
    {
      name: "liveLabel",
      type: "string",
      default: "\"Store live\"",
      description: "Label of the same button once the store is live.",
    },
    {
      name: "addLabel",
      type: "string",
      default: "\"Add product\"",
      description: "Label of the primary button next to the page title.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Inter Tight\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "images",
      type: "string[]",
      description: "Product image URLs, one per product, in order.",
    },
    {
      name: "products",
      type: "{ name: string; price: string }[]",
      description: "Products as name and price pairs, shown in tiles and table.",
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
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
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
  ]}
/>