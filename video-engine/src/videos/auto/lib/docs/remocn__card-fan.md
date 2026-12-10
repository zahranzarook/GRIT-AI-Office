## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { CardFan } from "../lib/remocn/remocn/card-fan";

const CardFanScene = () => (
  <CardFan
    title="Your top formats"
    accentWord={2}
    pick={1}
    caption="Launch films are 41% of this month’s renders"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="CardFan"
    component={CardFanScene}
    durationInFrames={264}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A title writes in while a stack of cards drops, fans out, and lifts the `pick` card forward. A caption then writes in word by word. Pass your own `title` (with `accentWord` tinting one word), up to six `cards`, the `pick` index and the `caption`; it ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"Your top formats\"",
      description: "Title above the fan.",
    },
    {
      name: "accentWord",
      type: "number",
      default: "2",
      description: "Index of the title word shown in the accent color.",
    },
    {
      name: "cards",
      type: "{ label: string; color: string; meta?: string; glyph?: 'launch' | 'list' | 'play' | 'cursor' | 'spark' }[]",
      default: "DEFAULT_CARDS",
      description: "Two to six cards. Glyph is one of launch, list, play, cursor, spark.",
    },
    {
      name: "pick",
      type: "number",
      default: "0",
      description: "Zero-based index of the card that lifts forward.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"Launch films are 41% of this month’s renders\"",
      description: "Line of text written in under the fan.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships light and dark.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color override.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Shader preset id for the animated background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Partial shader parameters that override the ground preset.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Onest\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between title words as the title rises in.",
    },
    {
      name: "blur",
      type: "number",
      default: "3",
      description: "Blur in pixels on the cards that step back when one is picked.",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>