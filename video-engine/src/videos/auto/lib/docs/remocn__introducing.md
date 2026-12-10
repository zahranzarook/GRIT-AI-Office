## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { Introducing } from "../lib/remocn/remocn/introducing";

const IntroducingScene = () => (
  <Introducing
    eyebrow="Introducing"
    name="remocn"
    tagline="Launch-video scenes for Remotion. Copy, paste, render."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="Introducing"
    component={IntroducingScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A large eyebrow settles in the centre and lifts to make room, then the name lands with a sweep of light and the tagline rises word by word. Pass `eyebrow`, `name` or `logo`, `tagline` and `accent`. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "eyebrow",
      type: "string",
      default: "\"Introducing\"",
      description: "Small line that settles then lifts before the name lands.",
    },
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Product name; Remocn renders the real logo.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Mark set before the name, sized to its cap height.",
    },
    {
      name: "tagline",
      type: "string",
      default: "\"Launch-video scenes for Remotion. Copy, paste, render.\"",
      description: "One line under the lockup.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Colour of the light passing through the name.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage fill colour; overrides the theme background.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geist\"",
      description: "Typeface for the tagline. Load the font in your project first.",
    },
    {
      name: "pass",
      type: "number",
      default: "44",
      description: "Frames the beam takes to cross the name.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between tagline words as they rise in.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette and ground.",
    },
  ]}
/>