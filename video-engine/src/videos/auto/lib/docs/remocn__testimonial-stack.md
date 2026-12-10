## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TestimonialStack } from "../lib/remocn/remocn/testimonial-stack";

const TestimonialStackScene = () => (
  <TestimonialStack
    quotes={[
      {
        text: "We shipped our launch video in an afternoon.",
        highlight: "in an afternoon",
        name: "Maya Chen",
        role: "Founder, Kitebase",
        handle: "@mayachen",
        source: "x",
      },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="TestimonialStack"
    component={TestimonialStackScene}
    durationInFrames={472}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each quote card slides in from alternating sides and lands on a growing, slightly rotated pile; the highlighted phrase is marked inside the text. With `ending="fan"` the pile then spreads into a grid under a `title` (the fan adds about 60 frames). Pass `quotes` with name, role and optional handle, stars and highlight. Ships light and dark via `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "quotes",
      type: "TestimonialQuote[]",
      default: "DEFAULT_QUOTES",
      description: "Quote cards: text, name, role, plus optional highlight, handle, stars, date, source.",
    },
    {
      name: "ending",
      type: "\"pile\" | \"fan\"",
      default: "\"pile\"",
      description: "How the stack ends: stay as a pile, or fan out into a grid.",
    },
    {
      name: "title",
      type: "string",
      default: "\"What builders said after launch week\"",
      description: "Heading shown over the grid when `ending` is \"fan\".",
    },
    {
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Color scheme. Ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "framesPerQuote",
      type: "number",
      default: "50",
      description: "Frames between each card landing.",
    },
    {
      name: "radius",
      type: "number",
      default: "20",
      description: "Corner radius of the cards, in px.",
    },
    {
      name: "tilt",
      type: "number",
      default: "1",
      description: "Rotation of the piled cards; 0 lays them straight.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color of the cards and title; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Instrument Sans\"",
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
      name: "ground",
      type: "GshPresetId",
      description: "gradients.sh preset id for the animated ground.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the ground shader parameters.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accepted for API consistency; the color comes from the ground.",
    },
  ]}
/>