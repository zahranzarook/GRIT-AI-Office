## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SendFountain } from "../lib/remocn/remocn/send-fountain";

const SendFountainScene = () => (
  <SendFountain prompt="Build a launch dashboard for the v2 release" stat={47200} statDelta="+18%" />
);

export const RemotionRoot = () => (
  <Composition
    id="SendFountain"
    component={SendFountainScene}
    durationInFrames={288}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A prompt bar types a request and presses send, the answer ejects as six cards that fly up and snap into a launch-board window, then a metric ticks up and signup avatars and a live badge arrive. Pass `prompt`, `appTitle`, `heroTitle`, `stat` with `statLabel` and `statDelta` to make it yours, and `images` with your own pictures for the hero and cover cards (the default image files only exist in the Remocn repo). It ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Visual theme; ships dark and light.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#ff5a1f\"",
      description: "Accent color for the send button and highlights.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "prompt",
      type: "string",
      default: "\"Build a launch dashboard for the v2 release\"",
      description: "Request typed into the prompt bar.",
    },
    {
      name: "appTitle",
      type: "string",
      default: "\"Launch board\"",
      description: "Title shown in the app window chrome.",
    },
    {
      name: "heroTitle",
      type: "string",
      default: "\"Launch film\"",
      description: "Title of the large video card.",
    },
    {
      name: "stat",
      type: "number",
      default: "47200",
      description: "Final value of the headline metric.",
    },
    {
      name: "statLabel",
      type: "string",
      default: "\"Weekly active\"",
      description: "Label under the headline metric.",
    },
    {
      name: "statDelta",
      type: "string",
      default: "\"+18%\"",
      description: "Change badge shown next to the metric.",
    },
    {
      name: "chartTitle",
      type: "string",
      default: "\"Signups\"",
      description: "Title of the chart card.",
    },
    {
      name: "ctaLabel",
      type: "string",
      default: "\"Publish\"",
      description: "Button in the app window's top bar.",
    },
    {
      name: "images",
      type: "string[]",
      description: "Image URLs for the hero and cover cards; defaults ship with Remocn only.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Onest\"",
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
      description: "Preset id for the gradients.sh background shader.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the shader parameters of the chosen ground.",
    },
  ]}
/>