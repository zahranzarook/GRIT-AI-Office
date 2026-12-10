## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TiltSettleList } from "../lib/remocn/remocn/tilt-settle-list";

const TiltSettleListScene = () => (
  <TiltSettleList title="Your top scenes" heroTitle="Zoom Blur" heroMeta="Transition · 2.4k renders" />
);

export const RemotionRoot = () => (
  <Composition
    id="TiltSettleList"
    component={TiltSettleListScene}
    durationInFrames={252}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A title appears, a tilted player card swings in and settles while a checklist of lines steps forward one by one, then ranked rows with thumbnails slide in. Pass `title`, `heroTitle`, `heroMeta`, `lines` and `rows` to make it yours, and `heroSrc` plus `src` on each row with your own images (the default files only exist in the Remocn repo). It ships dark and light through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"Your top scenes\"",
      description: "Heading above the list.",
    },
    {
      name: "accentWord",
      type: "number",
      default: "1",
      description: "Index of the title word drawn in the accent color.",
    },
    {
      name: "heroTitle",
      type: "string",
      default: "\"Zoom Blur\"",
      description: "Title on the tilted player card.",
    },
    {
      name: "heroMeta",
      type: "string",
      default: "\"Transition · 2.4k renders\"",
      description: "Secondary line under the hero title.",
    },
    {
      name: "heroSrc",
      type: "string",
      description: "Cover image URL for the player card; the default ships with Remocn only.",
    },
    {
      name: "lines",
      type: "string[]",
      default: "DEFAULT_LINES",
      description: "Checklist lines that step forward one after another.",
    },
    {
      name: "rows",
      type: "ListRow[]",
      description: "Ranked rows with title, meta and optional thumbnail src.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Visual theme; ships dark and light.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color; defaults per theme.",
    },
    {
      name: "ink",
      type: "string",
      description: "Main text color; defaults per theme.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Figtree\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between title words as the heading builds.",
    },
    {
      name: "step",
      type: "number",
      default: "14",
      description: "Frames each checklist line stays highlighted before the next one.",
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
      description: "Preset id for the gradients.sh background shader.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the shader parameters of the chosen ground.",
    },
  ]}
/>