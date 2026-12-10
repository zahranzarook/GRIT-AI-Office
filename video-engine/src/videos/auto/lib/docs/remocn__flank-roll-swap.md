In Remotion, Flank Roll Swap puts two words on either side of a photo in the middle of a line and rolls them letter by letter into new words, like swapping a studio name for "Out now". Use it for a release announcement around a hero image.

## How to build this in Remotion

You don't need `fitText`, `TransitionSeries` or a hand-built letter roll. Install the component and pass both pairs and your images:

```bash
npx shadcn@latest add @remocn/flank-roll-swap
```

The card, the side words and each letter roll are scheduled in `timeline.ts`; letters roll with `interpolate()` and `Easing`, the card pops with `spring()`, and images are drawn with Remotion's `Img`. Word widths are measured on a canvas before the first frame, held with `delayRender`. The ground is a live gradients.sh shader (`GshGround`).

## Good to know

- Length: 88 frames of motion at 30 fps (176 at 60 fps) with the default props. The demo plays 126 frames, which adds a hold after the swap. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion are doubled, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `gsh`, `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads Hanken Grotesk itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.
- A single image works: the pictures cycle with `images[cut % images.length]`, so one image just stays in place while the words roll.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FlankRollSwap } from "../lib/remocn/remocn/flank-roll-swap";

const FlankRollSwapScene = () => (
  <FlankRollSwap from={["Remocn", "Studio"]} to={["Out now", "on remocn.dev"]} accentWord="remocn.dev" images={["/photos/hero.jpg"]} />
);

export const RemotionRoot = () => (
  <Composition
    id="FlankRollSwap"
    component={FlankRollSwapScene}
    durationInFrames={252}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A two-part line sits on either side of an image, then each side rolls letter by letter into the `to` pair while the pictures cycle. The default photos use `staticFile(...)` paths that only exist in the Remocn repo, so pass your own URLs in `images`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop. It ships in light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "from",
      type: "[string, string]",
      default: "[\"Remocn\", \"Studio\"]",
      description: "Left and right words shown first.",
    },
    {
      name: "to",
      type: "[string, string]",
      default: "[\"Out now\", \"on remocn.dev\"]",
      description: "Left and right words they roll into.",
    },
    {
      name: "accentWord",
      type: "string",
      default: "\"remocn.dev\"",
      description: "Word in `to` tinted with the accent color.",
    },
    {
      name: "images",
      type: "string[]",
      description: "Image URLs cycled in the middle; defaults to repo-only files.",
    },
    {
      name: "swapAt",
      type: "number",
      default: "48",
      description: "Frame the left words start to roll; the right side follows 6 frames later.",
    },
    {
      name: "stagger",
      type: "number",
      default: "1.2",
      description: "Frames between letters as a word rolls.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color override; falls back to the theme accent.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color override; falls back to the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Hanken Grotesk\"",
      description: "Typeface for the copy. Hanken Grotesk loads by default; load any other face in your project first.",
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
    {
      name: "ground",
      type: "GshPresetId",
      description: "Gradient ground preset id for the backdrop.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Partial gradient parameters that tweak the chosen ground preset.",
    },
  ]}
/>

## Common questions

### How do I make two words on either side of a photo roll into new words in Remotion?

Install Flank Roll Swap with `npx shadcn@latest add @remocn/flank-roll-swap`, pass `from` and `to` as two-word pairs and your image URLs in `images`. Each side rolls letter by letter into its new word.

### Can I use one image?

Yes. With one image the photo stays the same through the swap.

### Why don't the default photos show in my project?

They are `staticFile()` paths that only exist in the Remocn repo. Pass your own URLs in `images`.

## Related effects

- [Width Lock](/docs/typography/width-lock): a plain text swap with no images.
- [Photo Fill Type](/docs/typography/photo-fill-type): a bold word opens onto a photo.
- [Layout Swap](/docs/typography/layout-swap): a headline grows line by line.
- [Word Gap Media](/docs/typography/word-gap-media): a video or image slides into a gap in a sentence.