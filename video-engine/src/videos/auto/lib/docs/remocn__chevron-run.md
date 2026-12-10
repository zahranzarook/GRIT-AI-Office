## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ChevronRun } from "../lib/remocn/remocn/chevron-run";

const ChevronRunScene = () => <ChevronRun value="+312%" caption="growth since launch" />;

export const RemotionRoot = () => (
  <Composition
    id="ChevronRun"
    component={ChevronRunScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A full-frame wall of up-chevrons races upward in staggered columns, then column by column brakes and locks into one giant chevron that fuses solid in a gradient. The figure drops into the cut-out under it and a serif caption follows. Pass `value` and `caption`. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"+312%\"",
      description: "The figure that lands under the giant chevron.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"growth since launch\"",
      description: "Serif italic line under the figure.",
    },
    {
      name: "columns",
      type: "number",
      default: "13",
      description: "Columns of chevrons in the racing wall.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color of the chevron gradient.",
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
      default: "\"Bricolage Grotesque\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the figure.",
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
      description: "Playback multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>