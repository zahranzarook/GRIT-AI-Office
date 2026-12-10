In Remotion, Top Down Letters drops each letter of a short word in from above, one after another in a pronounced staircase, so every letter lands like a stamp. Use it for a single uppercase word or acronym that should enter with weight.

## Good to know

- Length: 60 frames of motion at 30 fps (120 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: Geist Sans through the `--font-geist-sans` CSS variable, with a system sans fallback. The font is set inline, so change it in the copied file; a `className` font does not override an inline style.
- The text is not uppercased for you: pass it in caps.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TopDownLetters } from "../lib/remocn/remocn/top-down-letters";

const TopDownLettersScene = () => (
  <TopDownLetters text="Signal" staggerDelay={3} distance={46} />
);

export const RemotionRoot = () => (
  <Composition
    id="TopDownLetters"
    component={TopDownLettersScene}
    durationInFrames={120}
    fps={60}
    width={1280}
    height={720}
  />
);
```

### With Backdrop

The component renders transparent — supply the background via `Backdrop`. It ships single-theme; edit the copied file to re-theme colors.

Pair with `Backdrop` to place the text inside a full-frame fill with a rounded, shadowed content frame:

```tsx
import { Composition } from "remotion";
import { TopDownLetters } from "../lib/remocn/remocn/top-down-letters";
import { Backdrop } from "../lib/remocn/remocn/backdrop";

const TopDownLettersScene = () => (
  <Backdrop fill={{ type: "color", value: "#ffffff" }}>
    <TopDownLetters text="Signal" staggerDelay={3} distance={46} />
  </Backdrop>
);

export const RemotionRoot = () => (
  <Composition
    id="TopDownLetters"
    component={TopDownLettersScene}
    durationInFrames={120}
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
      description: "The text to reveal",
    },
    {
      name: "staggerDelay",
      type: "number",
      default: "3",
      description: "Per-character delay in frames. Larger values make the staircase more pronounced.",
    },
    {
      name: "distance",
      type: "number",
      default: "46",
      description: "Vertical travel in pixels each letter descends from above. Animates to 0.",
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
      name: "className",
      type: "string",
      description: "Optional className passed to the underlying span",
    },
  ]}
/>