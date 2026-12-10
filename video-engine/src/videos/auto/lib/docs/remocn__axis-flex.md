In Remotion, Axis Flex animates a single gradient word so it stretches and thickens like an elastic variable font: each letter rides a wave between a light condensed cut and a wide medium cut, changing width and weight, then snaps to a final style with a spring. Use it for a beat about flexibility or range, or to show off a variable typeface.

## How to build this in Remotion

You don't need Roboto Flex or a hand-written `font-variation-settings` loop. Install the component and pass your word:

```bash
npx shadcn@latest add @remocn/axis-flex
```

It drives the `wdth` and `wght` axes of Mona Sans per letter with `interpolate()` and `Easing.bezier`, and the final snap is a `spring()` (damping 14, stiffness 170). Letter widths are measured before the first frame (held with `delayRender`) so the word stays centered while it flexes.

## Good to know

- Length: 124 frames of motion at 30 fps (248 at 60 fps) with the default props; the demo plays 150 frames, which adds a hold. The timing is fixed: a longer composition only holds the last frame longer. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion are doubled, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads Mona Sans as a variable font itself through `@remotion/google-fonts`. A font you pass through `fontFamily` must have `wdth` and `wght` axes, and you load it.
- `settleAt` is in 30 fps frames at any composition frame rate (default 84), so you don't rescale it for 60 fps.
- The final style is `wdth 120, wght 460`, the wave runs between `wdth 75, wght 200` and `wdth 125, wght 500`. There is no prop for them: change the `FINAL`, `LOW` and `HIGH` constants in the copied file.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { AxisFlex } from "../lib/remocn/remocn/axis-flex";

const AxisFlexScene = () => (
  <AxisFlex word="flexible" line="One font, every mood" accent="#3B5BFD" />
);

export const RemotionRoot = () => (
  <Composition
    id="AxisFlex"
    component={AxisFlexScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each letter rides an equalizer wave between a light condensed cut and a wide medium cut, so the word breathes in width and weight. At frame 84 the letters snap one by one to the final style with a spring, then the narrow second line squeezes in underneath. Pass `word` and `line`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"elastic\"",
      description: "The word that flexes.",
    },
    {
      name: "line",
      type: "string",
      default: "\"One family, every width\"",
      description: "Second line, set in the narrow cut under the word.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color blended into the word's gradient fill.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Mona Sans\"",
      description: "Typeface for the copy. Mona Sans loads by default; load any other face in your project first.",
    },
    {
      name: "settleAt",
      type: "number",
      default: "84",
      description: "Frame the letters stop flexing and snap to their final cut; the second line follows.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between letters as they snap.",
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
      default: "\"dark\"",
      description: "Ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
  ]}
/>

## Common questions

### How would I animate a single gradient word in Remotion so it stretches and thickens like an elastic variable font?

Install Axis Flex with `npx shadcn@latest add @remocn/axis-flex` and pass `word` and `line`. It flexes width and weight per letter, then snaps each letter to the final style at `settleAt`.

### Can I choose the final weight and width?

Not through props. Edit the `FINAL` constant in the copied file.

## Related effects

- [Weight Wave](/docs/typography/weight-wave): a weight swell across the letters with no width change.
- [Font Cycle](/docs/typography/font-cycle): one word flipping through different typefaces.
- [Shed Weight](/docs/typography/shed-weight): one line at growing sizes with optical weights.
- [Enhance Count](/docs/typography/enhance-count): a thin blurry line that sharpens into a heavier weight.