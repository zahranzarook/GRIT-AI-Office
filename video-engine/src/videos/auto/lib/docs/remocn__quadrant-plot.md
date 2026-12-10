## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { QuadrantPlot } from "../lib/remocn/remocn/quadrant-plot";

const QuadrantPlotScene = () => (
  <QuadrantPlot
    xLabels={["Slow", "Fast"]}
    yLabels={["Hard", "Easy"]}
    brand={{ label: "remocn", x: 0.9, y: 0.88 }}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="QuadrantPlot"
    component={QuadrantPlotScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Axes and corner marks draw in, the competitor dots drop onto the grid, and then the brand marker flies in along a curved path and lands in its quadrant. A ring, a wash and a guide line spotlight it afterwards. Pass `points` and `brand` as 0-1 coordinates, and `xLabels` and `yLabels` for the two axes. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "xLabels",
      type: "[string, string]",
      default: "[\"Slow\", \"Fast\"]",
      description: "Low and high ends of the horizontal axis, left then right.",
    },
    {
      name: "yLabels",
      type: "[string, string]",
      default: "[\"Hard\", \"Easy\"]",
      description: "Low and high ends of the vertical axis, bottom then top.",
    },
    {
      name: "points",
      type: "QuadrantPoint[]",
      default: "DEFAULT_POINTS",
      description: "Competitor dots: label plus x and y from 0 to 1.",
    },
    {
      name: "brand",
      type: "QuadrantPoint",
      default: "DEFAULT_BRAND",
      description: "The hero marker that lands last, with label and x, y from 0 to 1.",
    },
    {
      name: "stagger",
      type: "number",
      default: "4",
      description: "Frames between competitor dots dropping in.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Colour of the brand marker before the spotlight wash.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier; 1 is the designed pace.",
    },
  ]}
/>