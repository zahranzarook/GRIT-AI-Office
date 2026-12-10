## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LeaderboardClimb } from "../lib/remocn/remocn/leaderboard-climb";

const LeaderboardClimbScene = () => (
  <LeaderboardClimb
    title="Top launches"
    toRank={3}
    self={{ name: "remocn", tagline: "Launch videos from code", from: 598, to: 1284 }}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="LeaderboardClimb"
    component={LeaderboardClimbScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A leaderboard panel lists up to eight products, then the highlighted row starts at the bottom and climbs past them one by one while its score counts up. It lands on a rank-up badge. Pass your own `entries`, `self` (name, tagline, start and end score) and `toRank`. It ships dark and light through the `theme` prop.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light panel styling.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the highlighted row.",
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
      default: "\"Onest\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Top launches\"",
      description: "Panel title in the header.",
    },
    {
      name: "subtitle",
      type: "string",
      default: "\"Today · Launch league\"",
      description: "Small line under the panel title.",
    },
    {
      name: "productLabel",
      type: "string",
      default: "\"PRODUCT\"",
      description: "Column header over the product names.",
    },
    {
      name: "scoreLabel",
      type: "string",
      default: "\"UPVOTES\"",
      description: "Column header over the scores.",
    },
    {
      name: "gainLabel",
      type: "string",
      default: "\"today\"",
      description: "Word after the climb count on your row's badge.",
    },
    {
      name: "entries",
      type: "LeaderboardEntry[]",
      description: "Competing rows with name, tagline and score; the first eight are used.",
    },
    {
      name: "self",
      type: "{ name: string; tagline: string; from: number; to: number }",
      description: "Your row: name, tagline, and the scores it climbs from and to.",
    },
    {
      name: "toRank",
      type: "number",
      default: "3",
      description: "Rank the highlighted row ends on, counting from 1.",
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
      name: "ground",
      type: "GshPresetId",
      description: "Gradient shader preset id for the background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the shader preset parameters.",
    },
  ]}
/>