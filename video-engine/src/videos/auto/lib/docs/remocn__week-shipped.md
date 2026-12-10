In Remotion, Week Shipped rolls a weekly recap day by day: each weekday arrives in heavy bold type, followed by what shipped that day. Use it for a weekly changelog video.

## Good to know

- Length: 116 frames of motion at 30 fps (232 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads Unbounded itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { WeekShipped } from "../lib/remocn/remocn/week-shipped";

const WeekShippedScene = () => (
  <WeekShipped entries={[{ day: "Monday,", item: "captions that keep up." }, { day: "Tuesday,", item: "shaders you can scrub." }]} />
);

export const RemotionRoot = () => (
  <Composition
    id="WeekShipped"
    component={WeekShippedScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each entry rolls in as a day name followed by its shipped item, stepping through the week at a fitted pace. Pass `entries` with `day` and `item` for each line. It ships in light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "entries",
      type: "WeekShippedEntry[]",
      default: "DEFAULT_ENTRIES",
      description: "List of `{ day, item }` pairs, one per line.",
    },
    {
      name: "beat",
      type: "number",
      default: "13",
      description: "Frames between one day and the next.",
    },
    {
      name: "hold",
      type: "number",
      default: "36",
      description: "Frames the last day holds before the end.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color override; falls back to the theme accent.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background color override; falls back to the theme background.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Unbounded\"",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark; picks the palette.",
    },
  ]}
/>