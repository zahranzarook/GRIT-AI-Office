## Usage

`ShadowSweepText` keeps the text at constant opacity for the complete cycle.
Frames 0–23 move a directional mask and a broad Gaussian shadow field to the
right, uncovering the line without exposing a rectangular layer. After a
three-frame hold, the same paired motion returns from the left and covers the
line by frame 36. Independently, the text eases 96 pixels up and 16 pixels left
across the shot.

The component paints its own near-black violet background. That field and the
slightly darker shadow are part of the animation rather than preview chrome, so
the installed result matches the customizer without requiring a separate
backdrop.

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ShadowSweepText } from "../lib/remocn/remocn/shadow-sweep-text";

const ShadowSweepTextScene = () => (
  <ShadowSweepText text="are abandoned" />
);

export const RemotionRoot = () => (
  <Composition
    id="ShadowSweepText"
    component={ShadowSweepTextScene}
    durationInFrames={74}
    fps={60}
    width={1280}
    height={720}
  />
);
```

### Tuning The Shadow

`backgroundColor` fills the canvas. By default, `shadowColor` inherits that
same color, so the radial field is visible over the letters without becoming a
separate black shape on the blue field. It still fades to transparency
horizontally and vertically. Reducing `shadowSoftness` makes the reveal feel
like a hard wipe, while increasing it leaves more of each glyph partially
covered.

```tsx
<ShadowSweepText
  text="built for motion"
  backgroundColor="#030012"
  shadowColor="#030012"
  shadowSoftness={130}
  rise={96}
  driftLeft={16}
/>
```

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      required: true,
      description: "Single-line copy rendered beneath both shadow layers",
    },
    {
      name: "fontSize",
      type: "number",
      default: "96",
      description: "Font size in pixels",
    },
    {
      name: "color",
      type: "string",
      default: '"#aaa6b5"',
      description: "Text color",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "700",
      description: "CSS font-weight",
    },
    {
      name: "backgroundColor",
      type: "string",
      default: '"#030012"',
      description: "Canvas color",
    },
    {
      name: "shadowColor",
      type: "string",
      default: "backgroundColor",
      description: "Color at the center of the moving Gaussian shadow; inherits the background by default",
    },
    {
      name: "shadowSoftness",
      type: "number",
      default: "130",
      description: "Approximate width of each soft shadow edge in pixels",
    },
    {
      name: "rise",
      type: "number",
      default: "96",
      description: "Vertical travel from the starting position in pixels",
    },
    {
      name: "driftLeft",
      type: "number",
      default: "16",
      description: "Horizontal travel toward the left in pixels",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier",
    },
    {
      name: "className",
      type: "string",
      description: "Optional className passed to the full-frame root",
    },
  ]}
/>