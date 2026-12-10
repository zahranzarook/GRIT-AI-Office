## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FrostedClear } from "../lib/remocn/remocn/frosted-clear";

const FrostedClearScene = () => <FrostedClear title="10×" kicker="Faster renders" />;

export const RemotionRoot = () => (
  <Composition
    id="FrostedClear"
    component={FrostedClearScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A rounded frosted panel blurs a gradient scene and a big `title` behind it. A clear circle opens from the center of the panel with a glinting edge, the content settles and the panel border returns. Pass a short `title` (for example "10×") and a `kicker`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"10×\"",
      description: "Large stat or headline in the center.",
    },
    {
      name: "kicker",
      type: "string",
      default: "\"Faster renders\"",
      description: "Small label under the title.",
    },
    {
      name: "clear",
      type: "number",
      default: "64",
      description: "Frames the frost takes to clear from the middle out.",
    },
    {
      name: "blur",
      type: "number",
      default: "30",
      description: "Blur of the frosted glass, in pixels at 720p.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color tint in the background ground.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink. Replaces the mesh fill of the title with a solid color.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Sora\"",
      description: "Typeface for the title. Load the font in your project first.",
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