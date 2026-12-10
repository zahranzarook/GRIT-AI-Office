In Remotion, Zoom Words opens uncomfortably close: huge words appear one at a time in a long line and the camera follows the newest word off the edge of the frame. Use it for an intro that should feel immediate.

## Good to know

- Length: 63 frames of motion at 30 fps (126 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: Geist Sans through the `--font-geist-sans` CSS variable, with a system sans fallback. The font is set inline, so change it in the copied file; a `className` font does not override an inline style.

## Usage

The first word fades in centered and the camera holds still. The whole phrase then reveals on one clock with a short gentle ramp-up settling into constant speed — the measured profile of the reference — with each word sliding in on a small diagonal, lightly softened but always readable, while the camera rides the growing line and stops with the last word centered. The shot starts `blur` em out of focus and sharpens over `blurFrames`. Meant to be hard-cut into the next scene (in the reference, a typewriter scene follows the cut).

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ZoomWords } from "../lib/remocn/remocn/zoom-words";

const ZoomWordsScene = () => (
  <ZoomWords text="Still piecing together tools" />
);

export const RemotionRoot = () => (
  <Composition
    id="ZoomWords"
    component={ZoomWordsScene}
    durationInFrames={150}
    fps={60}
    width={1280}
    height={720}
  />
);
```

### With Backdrop

The component renders transparent — supply the background via `Backdrop`. The reference pairs it with a dark-to-violet vertical gradient.

```tsx
import { Composition } from "remotion";
import { ZoomWords } from "../lib/remocn/remocn/zoom-words";
import { Backdrop } from "../lib/remocn/remocn/backdrop";

const ZoomWordsScene = () => (
  <Backdrop
    fill={{
      type: "gradient",
      value: "linear-gradient(180deg, #0a0612 25%, #6a3fd6 100%)",
    }}
  >
    <ZoomWords text="Still piecing together tools" />
  </Backdrop>
);

export const RemotionRoot = () => (
  <Composition
    id="ZoomWords"
    component={ZoomWordsScene}
    durationInFrames={150}
    fps={60}
    width={1280}
    height={720}
  />
);
```

### Syncing

The exported `zoomWordsLength(text, wordGap)` helper returns the frame on which the camera settles after the last word — cut to the next scene at or shortly after it.

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      required: true,
      description: "The phrase to reveal; it may be arbitrarily long",
    },
    {
      name: "wordGap",
      type: "number",
      default: "12",
      description: "Frames between word reveals",
    },
    {
      name: "fontSize",
      type: "number",
      default: "64",
      description: "Base font size in pixels before the camera zoom",
    },
    {
      name: "zoom",
      type: "number",
      default: "2.2",
      description: "Camera scale applied to the whole shot",
    },
    {
      name: "anchor",
      type: "number",
      default: "0.5",
      description: "Horizontal fraction of the frame the camera holds — the first word appears centered on it",
    },
    {
      name: "blur",
      type: "number",
      default: "0.04",
      description: "Starting defocus in em, sharpening to zero over blurFrames",
    },
    {
      name: "blurFrames",
      type: "number",
      default: "60",
      description: "Frames the focus pull takes",
    },
    {
      name: "color",
      type: "string",
      default: "\"#cfc2ff\"",
      description: "Text color (any valid CSS color)",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "CSS font-weight",
    },
    {
      name: "className",
      type: "string",
      description: "Optional className passed to the underlying span",
    },
  ]}
/>