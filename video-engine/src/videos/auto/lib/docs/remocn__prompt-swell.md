## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PromptSwell } from "../lib/remocn/remocn/prompt-swell";

const PromptSwellScene = () => (
  <PromptSwell
    prompt="Build a pricing page for our scheduling app"
    src="/shots/app-hero.png"
    tiers={[
      { name: "Solo", price: "$9" },
      { name: "Team", price: "$29" },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="PromptSwell"
    component={PromptSwellScene}
    durationInFrames={312}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A prompt card types your request and is sent, then it swells into a builder window with a checklist of steps on one side and a page preview on the other. The preview builds a hero, scrolls to pricing tiers and a waitlist, publishes, and a live toast appears. Pass `prompt`, `steps`, `tiers`, `url`, and `src` (your own hero image, since the default file only exists in the Remocn repo). It ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark interface.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#ff7a3d\"",
      description: "Accent color for the send button and highlights.",
    },
    {
      name: "prompt",
      type: "string",
      default: "\"Build a launch page for our video kit with a hero, pricing and a waitlist\"",
      description: "The request typed into the prompt card.",
    },
    {
      name: "src",
      type: "string",
      default: "staticFile(\"studio.png\")",
      description: "Hero image shown in the generated page.",
    },
    {
      name: "url",
      type: "string",
      default: "\"preview.remocn.dev\"",
      description: "Address shown in the preview browser bar.",
    },
    {
      name: "steps",
      type: "string[]",
      description: "Up to three checklist steps shown while building.",
    },
    {
      name: "tiers",
      type: "PromptSwellTier[]",
      description: "Pricing tiers: name, price and optional features.",
    },
    {
      name: "headline",
      type: "string",
      default: "\"Launch videos, built from code.\"",
      description: "Headline of the generated page's hero.",
    },
    {
      name: "pricingTitle",
      type: "string",
      default: "\"Simple pricing\"",
      description: "Heading over the pricing tiers.",
    },
    {
      name: "ctaLabel",
      type: "string",
      default: "\"Join waitlist\"",
      description: "Label of the waitlist buttons in the nav and the form.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geist\"",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Gradient shader preset for the background.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the shader preset parameters.",
    },
  ]}
/>