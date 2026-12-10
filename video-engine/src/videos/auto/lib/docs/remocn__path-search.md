## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PathSearch } from "../lib/remocn/remocn/path-search";

const PathSearchScene = () => (
  <PathSearch
    cols={17}
    rows={9}
    start={[1, 4]}
    goal={[15, 4]}
    startLabel="Start"
    goalLabel="Goal"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="PathSearch"
    component={PathSearchScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A grid fades in with walls and labelled start and goal cells. A flood front spreads from the start one step at a time, tinting cells, until it reaches the goal; the shortest route is then traced as a glowing line back to the start. Pass `cols`, `rows`, `start`, `goal` and `walls` to change the maze. The timing scales with route length. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "cols",
      type: "number",
      default: "17",
      description: "Number of grid columns.",
    },
    {
      name: "rows",
      type: "number",
      default: "9",
      description: "Number of grid rows.",
    },
    {
      name: "start",
      type: "[number, number]",
      default: "[1, 4]",
      description: "Start cell as [column, row].",
    },
    {
      name: "goal",
      type: "[number, number]",
      default: "[15, 4]",
      description: "Goal cell as [column, row].",
    },
    {
      name: "walls",
      type: "PathSearchWall[]",
      default: "DEFAULT_WALLS",
      description: "Wall rectangles in grid units: col, row, w, h.",
    },
    {
      name: "startLabel",
      type: "string",
      default: "\"Start\"",
      description: "Label on the start cell.",
    },
    {
      name: "goalLabel",
      type: "string",
      default: "\"Goal\"",
      description: "Label on the goal cell.",
    },
    {
      name: "floodStep",
      type: "number",
      default: "1.45",
      description: "Frames per cell as the search floods outward.",
    },
    {
      name: "trace",
      type: "number",
      default: "32",
      description: "Frames the found route takes to draw.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the route start and highlights.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships dark and light.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>