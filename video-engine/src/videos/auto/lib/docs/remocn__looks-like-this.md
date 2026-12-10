## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LooksLikeThis } from "../lib/remocn/remocn/looks-like-this";

const LooksLikeThisScene = () => (
  <LooksLikeThis
    lead="Your next launch looks like"
    word="this"
    src="/shots/product.png"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="LooksLikeThis"
    component={LooksLikeThisScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The `lead` sentence writes in with a small thumbnail chip inline before the `end` punctuation. The chip then grows into a large framed image with player chrome while the italic `word` takes its place in the sentence. Pass your own image through `src`; the default is a `staticFile` image from the Remocn repo. The timeline scales with the composition length, and it ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "lead",
      type: "string",
      default: "\"Your next launch looks like\"",
      description: "Sentence that leads into the image.",
    },
    {
      name: "word",
      type: "string",
      default: "\"this\"",
      description: "Italic word that ends up beside the image.",
    },
    {
      name: "end",
      type: "string",
      default: "\".\"",
      description: "Closing punctuation after the word.",
    },
    {
      name: "src",
      type: "string",
      description: "Image URL for the hero frame. Defaults to a repo-only file.",
    },
    {
      name: "aspect",
      type: "number",
      default: "16 / 9",
      description: "Aspect ratio of the hero frame.",
    },
    {
      name: "duration",
      type: "string",
      default: "\"0:30\"",
      description: "Clip length shown on the player chrome.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2.5",
      description: "Frames between lead words appearing, at the default 150-frame length.",
    },
    {
      name: "radius",
      type: "number",
      default: "16",
      description: "Corner radius of the grown video, in px at 1280 wide.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color for the italic word. Defaults depend on theme.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid background. Use 'transparent' to drop the ground.",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships light and dark.",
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
  ]}
/>