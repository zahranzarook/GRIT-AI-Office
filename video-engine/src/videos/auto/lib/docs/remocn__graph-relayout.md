## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { GraphRelayout } from "../lib/remocn/remocn/graph-relayout";

const GraphRelayoutScene = () => (
  <GraphRelayout theme="light" kicker="Workflow" cursorName="Sam" />
);

export const RemotionRoot = () => (
  <Composition
    id="GraphRelayout"
    component={GraphRelayoutScene}
    durationInFrames={316}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A graph starts with a prompt node and a short chain, then each layout step moves nodes into new positions while a named cursor drags one of them, with nodes entering, leaving and edges rewiring. Each layout carries a title that changes as the graph does. Pass `layouts` (positions and edges per step) with a `catalog` of node specs to describe your own pipeline; `kicker` and `cursorName` set the label and cursor tag. It ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark interface.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color for edges and highlights.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "catalog",
      type: "Record<string, GraphNodeSpec>",
      default: "DEFAULT_CATALOG",
      description: "Node specs by id: label, icons, tint, columns, input text.",
    },
    {
      name: "layouts",
      type: "GraphLayout[]",
      default: "DEFAULT_LAYOUTS",
      description: "Ordered layouts: title, node positions (0 to 1), edges, optional note.",
    },
    {
      name: "kicker",
      type: "string",
      default: "\"Use case\"",
      description: "Small label shown above each layout title.",
    },
    {
      name: "cursorName",
      type: "string",
      default: "\"Mia\"",
      description: "Name tag on the dragging cursor.",
    },
    {
      name: "hold",
      type: "number",
      default: "36",
      description: "Frames the first layout holds before the first relayout.",
    },
    {
      name: "dots",
      type: "boolean",
      default: "true",
      description: "Dot grid behind the graph.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geist\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Gradient shader preset for the background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the shader preset parameters.",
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