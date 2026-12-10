## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { BranchTree } from "../lib/remocn/remocn/branch-tree";

const BranchTreeScene = () => <BranchTree depth={3} branching={[3, 4, 4]} title="variants" rootLabel="1 component" />;

export const RemotionRoot = () => (
  <Composition
    id="BranchTree"
    component={BranchTreeScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A single root node branches level by level into a growing fan of leaves, then the leaf count lands in large type with a caption. The count is the product of the branching, so 3 by 4 by 4 gives 48. Pass `depth` (1 to 5), `branching` as one number or one per level, `title` for the word after the count, and `rootLabel`. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "depth",
      type: "number",
      default: "3",
      description: "Number of branching levels, from 1 to 5.",
    },
    {
      name: "branching",
      type: "number | number[]",
      default: "[3, 4, 4]",
      description: "Children per node; one number, or one per level.",
    },
    {
      name: "title",
      type: "string",
      default: "\"variants\"",
      description: "Word shown after the final leaf count.",
    },
    {
      name: "rootLabel",
      type: "string",
      default: "\"1 component\"",
      description: "Label next to the root node.",
    },
    {
      name: "grow",
      type: "number",
      default: "12",
      description: "Frames each branch takes to grow to its node.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the leaf count.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color of the branches and count.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Space Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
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
      description: "Playback speed multiplier.",
    },
  ]}
/>