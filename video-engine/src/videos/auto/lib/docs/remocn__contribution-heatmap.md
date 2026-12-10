## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ContributionHeatmap } from "../lib/remocn/remocn/contribution-heatmap";

const ContributionHeatmapScene = () => <ContributionHeatmap value={12480} label="renders this year" weeks={52} />;

export const RemotionRoot = () => (
  <Composition
    id="ContributionHeatmap"
    component={ContributionHeatmapScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A grid of weekly columns and seven day rows fills in on a diagonal sweep, each cell popping in with a flash at its activity level. The grid then dims and sinks while a large counter rolls up to the total with a caption below it. Pass `value`, `label` and `weeks`. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "12480",
      description: "The total the counter rolls up to.",
    },
    {
      name: "label",
      type: "string",
      default: "\"renders this year\"",
      description: "Caption under the total.",
    },
    {
      name: "weeks",
      type: "number",
      default: "52",
      description: "Number of week columns in the grid; 4 at minimum.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the total.",
    },
    {
      name: "radius",
      type: "number",
      default: "0.26",
      description: "Cell corner radius, as a fraction of the cell size.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Colour of the filled cells and the flash as each one lands.",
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