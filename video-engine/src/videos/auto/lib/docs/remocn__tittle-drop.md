In Remotion, Tittle Drop sets a headline such as Ship it in minutes. and lets the dots of the i and j, and the closing period, drop in last on a light background. Use it for a launch hero line where a small, witty typographic detail makes it memorable.

## Good to know

- Length: 175 frames of motion at 30 fps (350 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads DM Sans itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TittleDrop } from "../lib/remocn/remocn/tittle-drop";

const TittleDropScene = () => <TittleDrop title="Ship it in minutes." subline="Launch videos from ready-made Remotion components." accent="#3B5BFD" />;

export const RemotionRoot = () => (
  <Composition
    id="TittleDrop"
    component={TittleDropScene}
    durationInFrames={450}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The headline fades in word by word with its i and j dots missing, while a bubble of dots waits above. The dots hop down one at a time onto the letters, the last one becoming the full stop, then the subline fades in. Pass `title`, `subline` and `accent`; it ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"Ship it in minutes.\"",
      description: "Headline text; every i and j is set dotless and a trailing period stays open.",
    },
    {
      name: "subline",
      type: "string",
      default: "\"Launch videos from ready-made Remotion components.\"",
      description: "Small grey line under the headline.",
    },
    {
      name: "accentDot",
      type: "number",
      default: "-1",
      description: "Which landing dot takes the accent (0-based, negative counts from the end).",
    },
    {
      name: "stagger",
      type: "number",
      default: "5",
      description: "Frames between words setting in.",
    },
    {
      name: "hopGap",
      type: "number",
      default: "12",
      description: "Frames between one dot hopping out of the bubble and the next.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the accented dot.",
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
      default: "\"DM Sans\"",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"light\"",
      description: "Color scheme; ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier for the whole timeline.",
    },
  ]}
/>