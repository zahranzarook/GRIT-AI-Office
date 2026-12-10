## Usage

The cursor walks the `points` array in order. Each leg takes a fixed 24 frames of travel, then rests
for that point's `hold` (default `15`). A point marked `click` fires a ripple when the cursor
arrives.

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SimulatedCursor } from "../lib/remocn/remocn/simulated-cursor";

const CursorScene = () => (
  <SimulatedCursor
    points={[
      { x: 200, y: 150, hold: 20 },
      { x: 800, y: 360, hold: 25, click: true },
      { x: 1050, y: 560, hold: 20 },
    ]}
    color="#171717"
    size={28}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SimulatedCursor"
    component={CursorScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

<Note title="Coordinates are canvas pixels">
  `x` and `y` are absolute pixels on the composition canvas, not normalized `0–1` values. On the
  standard `1280×720` canvas, `{ x: 640, y: 360 }` is dead center. Change the canvas size and the
  waypoints move with it.
</Note>

### Over a screenshot

The component renders transparent, so layer it above whatever it is pointing at.

```tsx
import { AbsoluteFill, Img, staticFile } from "remotion";
import { SimulatedCursor } from "../lib/remocn/remocn/simulated-cursor";

const DemoScene = () => (
  <AbsoluteFill>
    <Img src={staticFile("dashboard.png")} style={{ width: "100%", height: "100%" }} />
    <SimulatedCursor
      points={[
        { x: 320, y: 210, hold: 18 },
        { x: 760, y: 420, hold: 24, click: true },
      ]}
      color="#171717"
    />
  </AbsoluteFill>
);
```

## Timing

Budget the `Sequence` from the waypoints: `24` frames per leg plus each point's `hold`, counted at 30 fps. The default
three-point path runs about `93` of them, so a 60 fps `Sequence` needs about `186`; leave headroom for the click ripple to finish.

<PropsTable title="Props"
  rows={[
    {
      name: "points",
      type: "CursorPoint[]",
      default: "DEFAULT_POINTS",
      description: "Waypoints the cursor travels through, in order. Each is { x, y, hold?, click? } in absolute canvas pixels.",
    },
    {
      name: "color",
      type: "string",
      default: "\"#ffffff\"",
      description: "Fill color of the cursor arrow. Use a dark value over light UI screenshots.",
    },
    {
      name: "size",
      type: "number",
      default: "32",
      description: "Height of the cursor arrow in pixels.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Time multiplier applied as frame × speed. Above 1 the cursor completes its path sooner.",
    },
    {
      name: "className",
      type: "string",
      description: "Optional className passed to the wrapper element.",
    },
  ]}
/>

### CursorPoint

<PropsTable
  rows={[
    {
      name: "x",
      type: "number",
      required: true,
      description: "Horizontal position in canvas pixels.",
    },
    {
      name: "y",
      type: "number",
      required: true,
      description: "Vertical position in canvas pixels.",
    },
    {
      name: "hold",
      type: "number",
      default: "15",
      description: "Frames the cursor rests at this point after arriving, before starting the next leg.",
    },
    {
      name: "click",
      type: "boolean",
      default: "false",
      description: "Fires a click ripple when the cursor arrives at this point.",
    },
  ]}
/>