## Usage

`AnamorphicFlare` starts with a point of light near the left edge. It ignites,
stretches into a long horizontal streak with a hot core line and a tinted
glow, and sweeps across the frame. Your logo is revealed behind the head of
the streak through a soft-edged mask, so it appears left to right in the
light's wake. Ghost orbs sit mirrored across the frame center and slide the
opposite way, like real lens reflections. After the streak exits, a faint
tinted line is left across the frame.

```tsx
import { Img, staticFile } from "remotion";
import { AnamorphicFlare } from "../lib/remocn/remocn/anamorphic-flare";

export const LogoSting = () => (
  <AnamorphicFlare tint="#E5322D" coreColor="#FFFFFF">
    <Img src={staticFile("logo.svg")} style={{ height: 120 }} />
  </AnamorphicFlare>
);
```

`children` are centered in the frame at their own size. `y` moves the streak
vertically as a fraction of the height; the logo stays centered, so keep `y`
within the logo's height for the reveal to read as the light uncovering it.
The streak layer uses `mix-blend-mode: screen`, so it brightens the logo where
they overlap and works best on dark backgrounds. Ghost positions, sizes and
opacities come from Remotion's seeded `random()`, so the same `seed` always
renders the same frames.

## Timing

In 30 fps frames, at `speed={1}`:

| Frames | Motion |
| --- | --- |
| 0–6 | The point of light ignites at 7% of the width |
| 0–12 | The streak stretches from a point to 130% of the frame width |
| 4–26 | The head sweeps from 7% to 112% of the width, revealing the logo behind it |
| 20–28 | The streak, bloom and ghosts fade out |
| 24–40 | A faint tinted line fades up across the frame and holds |

The docs preview runs 140 frames at 60 fps. `speed` scales the timeline.

<PropsTable title="Props"
  rows={[
    { name: "children", type: "ReactNode", description: "Lockup revealed behind the streak, centered in the frame. Without it a placeholder lockup (a rounded mark and the word Remocn) is shown" },
    { name: "tint", type: "string", default: '"#E5322D"', description: "Color of the streak glow, bloom, ghosts and the residual line" },
    { name: "coreColor", type: "string", default: '"#FFFFFF"', description: "Hot core line and the center of the bloom" },
    { name: "backgroundColor", type: "string", default: '"#111111"', description: "Full-frame background" },
    { name: "ghosts", type: "number", default: "4", description: "Number of ghost orbs mirrored across the frame center, rounded" },
    { name: "y", type: "number", default: "0.5", description: "Vertical position of the streak, 0 to 1" },
    { name: "seed", type: "number", default: "2", description: "Seeds the ghost positions, sizes and opacities" },
    { name: "speed", type: "number", default: "1", description: "Playback multiplier" },
  ]}
/>