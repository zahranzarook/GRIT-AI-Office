In Remotion, Staggered Fade Up animates a headline word by word: each word slides up a few pixels and fades in after the one before it, so the line arrives in a wave. It is the neutral default for a long headline or a sentence of body copy.

## Good to know

- Length: 90 frames of motion at 30 fps (180 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: Geist Sans through the `--font-geist-sans` CSS variable, with a system sans fallback. The font is set inline, so change it in the copied file; a `className` font does not override an inline style.
- Each word moves on its own frames from the stagger, so a longer sentence takes longer: add `staggerDelay` frames per extra word to the natural length below.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { StaggeredFadeUp } from "../lib/remocn/remocn/staggered-fade-up";

const StaggeredFadeUpScene = () => (
  <StaggeredFadeUp text="Ship videos faster" staggerDelay={4} />
);

export const RemotionRoot = () => (
  <Composition
    id="StaggeredFadeUp"
    component={StaggeredFadeUpScene}
    durationInFrames={180}
    fps={60}
    width={1280}
    height={720}
  />
);
```

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      required: true,
      description: "The text to animate. Split on spaces into words.",
    },
    {
      name: "staggerDelay",
      type: "number",
      default: "4",
      description: "Frames between the start of each word's animation",
    },
    {
      name: "distance",
      type: "number",
      default: "20",
      description: "Vertical distance in pixels each word travels upward",
    },
    {
      name: "fontSize",
      type: "number",
      default: "72",
      description: "Font size in pixels",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "600",
      description: "CSS font-weight",
    },
    {
      name: "color",
      type: "string",
      default: "\"#171717\"",
      description: "Text color (any valid CSS color)",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier (1 = normal, 2 = twice as fast)",
    },
    {
      name: "className",
      type: "string",
      description: "Optional className passed to the underlying span",
    },
  ]}
/>