## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { VersusSplit } from "../lib/remocn/remocn/versus-split";

const VersusSplitScene = () => (
  <VersusSplit
    away="The old way"
    stats={[
      { label: "Time to ship", home: "1 day", away: "3 weeks" },
      { label: "Cost", home: "$0", away: "$12K" },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="VersusSplit"
    component={VersusSplitScene}
    durationInFrames={210}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The frame splits on a diagonal, both halves slam in and meet on a flashing seam, and a VS mark drops onto it. Stat rows then land one by one with the Remocn value on the left and the opponent value on the right, and a gradient wipe lights the Remocn half while the other side dims. Pass `away`, the two labels and `stats` as label, home and away strings. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "away",
      type: "string",
      default: "\"The old way\"",
      description: "The opponent, set in condensed caps on the right half. The left half is always the Remocn logo.",
    },
    {
      name: "homeLabel",
      type: "string",
      default: "\"Challenger\"",
      description: "Small label over the logo.",
    },
    {
      name: "awayLabel",
      type: "string",
      default: "\"Title holder\"",
      description: "Small label over the opponent.",
    },
    {
      name: "stats",
      type: "VersusStat[]",
      description: "Tale-of-the-tape rows, both sides land at once. Three read best.",
    },
    {
      name: "versus",
      type: "string",
      default: "\"VS\"",
      description: "The word that slams onto the seam.",
    },
    {
      name: "stagger",
      type: "number",
      default: "7",
      description: "Frames between stat rows as they land.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Barlow Condensed\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "The marker on the seam plates.",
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