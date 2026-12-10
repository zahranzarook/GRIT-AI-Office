In Remotion, Strikethrough Replace draws a line through the old text, then fades the new text in beneath it, like an editorial correction. Use it to show a problem being crossed out and replaced by your solution.

## Good to know

- Length: 120 frames of motion at 30 fps (240 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: Geist Sans through the `--font-geist-sans` CSS variable, with a system sans fallback. The font is set inline, so change it in the copied file; a `className` font does not override an inline style.

## Usage

Keep `from` and `to` short. The strike reads as a deliberate edit, and a long struck-out line is
hard to parse at speed.

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { StrikethroughReplace } from "../lib/remocn/remocn/strikethrough-replace";

const StrikethroughScene = () => (
  <StrikethroughReplace from="Manual video editing" to="One-click export" fontSize={48} />
);

export const RemotionRoot = () => (
  <Composition
    id="StrikethroughReplace"
    component={StrikethroughScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The line draws across `from` first, then `to` fades in beneath it — so the composition needs room
for both phases. Under-budgeting cuts the reveal.

### With Backdrop

The component renders transparent — supply the background via `Backdrop`.

```tsx
import { Composition } from "remotion";
import { Backdrop } from "../lib/remocn/remocn/backdrop";
import { StrikethroughReplace } from "../lib/remocn/remocn/strikethrough-replace";

const StrikethroughScene = () => (
  <Backdrop fill={{ type: "color", value: "#ffffff" }}>
    <StrikethroughReplace from="$99 / month" to="$29 / month" lineColor="#ff5e3a" />
  </Backdrop>
);
```

<PropsTable title="Props"
  rows={[
    {
      name: "from",
      type: "string",
      required: true,
      description: "The old text — the line is drawn across this string.",
    },
    {
      name: "to",
      type: "string",
      required: true,
      description: "The replacement text, revealed beneath the struck-out line.",
    },
    {
      name: "lineColor",
      type: "string",
      default: "\"#ff5e3a\"",
      description: "Color of the strike line. Defaults to a red-orange for maximum contrast against the text.",
    },
    {
      name: "fontSize",
      type: "number",
      default: "48",
      description: "Font size in pixels, applied to both strings.",
    },
    {
      name: "color",
      type: "string",
      default: "\"#171717\"",
      description: "Text color (any valid CSS color).",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "600",
      description: "CSS font-weight.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Time multiplier applied as frame × speed.",
    },
    {
      name: "className",
      type: "string",
      description: "Optional className passed to the root element.",
    },
  ]}
/>