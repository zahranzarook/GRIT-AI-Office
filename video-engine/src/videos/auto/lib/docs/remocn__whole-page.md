In Remotion, Whole Page animates a manifesto: serif paragraphs of beliefs fill the page in columns, one after another. Use it for a mission or values beat in a long-form brand film.

## Good to know

- Length: 344 frames of motion at 30 fps (688 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads Gloock itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { WholePage } from "../lib/remocn/remocn/whole-page";

const WholePageScene = () => (
  <WholePage title="What we believe" beliefs={["A launch video is part of the launch.", "Every frame you install is a file you can rewrite."]} />
);

export const RemotionRoot = () => (
  <Composition
    id="WholePage"
    component={WholePageScene}
    durationInFrames={780}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A title opens a page that fills with `beliefs` paragraph by paragraph, flowing into columns, with the active paragraph highlighted. Pass `beliefs` and `title` for your own manifesto. It ships in light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "beliefs",
      type: "string[]",
      default: "DEFAULT_BELIEFS",
      description: "Paragraphs that fill the page in order.",
    },
    {
      name: "title",
      type: "string",
      default: "\"What we believe\"",
      description: "Heading shown above the paragraphs.",
    },
    {
      name: "hold",
      type: "number",
      default: "40",
      description: "Frames the whole page holds at the end.",
    },
    {
      name: "pull",
      type: "number",
      default: "36",
      description: "Frames of the final pull back to the whole page.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color override; falls back to the theme accent.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background color override; falls back to the theme background.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Gloock\"",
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
      description: "Ships light and dark; picks the palette.",
    },
  ]}
/>