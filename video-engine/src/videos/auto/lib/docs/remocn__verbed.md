In Remotion, Verbed animates a dictionary entry for your product name: first defined as a noun, then as a verb, with pronunciation, inflected forms and an example sentence. Use it for a brand-voice beat where the product name has become a verb.

## Good to know

- Length: 174 frames of motion at 30 fps (348 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion`, `@remotion/google-fonts` from npm, plus the remocn helpers `glide`, `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- Font: loads Bitter itself through `@remotion/google-fonts`. Pass `fontFamily` to use your own face, and load that font in your project.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { Verbed } from "../lib/remocn/remocn/verbed";

const VerbedScene = () => (
  <Verbed headword="remocn" nounSense="a set of video scenes you copy into your repo." verbSense="to make the launch film in the same pull request." />
);

export const RemotionRoot = () => (
  <Composition
    id="Verbed"
    component={VerbedScene}
    durationInFrames={400}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A headword with pronunciation appears with its noun sense, then turns into its verb sense, inflections and an example sentence. Set `headword`, `nounSense`, `verbSense` and `example` to define your own product. It ships in light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "headword",
      type: "string",
      default: "\"remocn\"",
      description: "The word being defined.",
    },
    {
      name: "pronunciation",
      type: "string",
      default: "\"/rem-uh-kun/\"",
      description: "Pronunciation line under the headword.",
    },
    {
      name: "nounLabel",
      type: "string",
      default: "\"noun\"",
      description: "Part-of-speech label for the first sense.",
    },
    {
      name: "verbLabel",
      type: "string",
      default: "\"verb\"",
      description: "Part-of-speech label for the second sense.",
    },
    {
      name: "nounSense",
      type: "string",
      default: "\"a set of video scenes you copy into your repo and edit like any other code.\"",
      description: "Definition text for the noun sense.",
    },
    {
      name: "verbSense",
      type: "string",
      default: "\"to make the launch film in the same pull request as the feature.\"",
      description: "Definition text for the verb sense.",
    },
    {
      name: "inflections",
      type: "string[]",
      default: "[\"remocns\", \"remocned\", \"remocning\"]",
      description: "Inflected forms shown after the verb sense.",
    },
    {
      name: "example",
      type: "string",
      default: "\"We remocned the changelog before lunch.\"",
      description: "Example sentence using the word as a verb.",
    },
    {
      name: "turnAt",
      type: "number",
      default: "84",
      description: "Frame the entry turns from noun to verb.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between words as a sense writes in.",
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
      default: "\"Bitter\"",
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