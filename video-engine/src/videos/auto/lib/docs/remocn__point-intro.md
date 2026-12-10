## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PointIntro } from "../lib/remocn/remocn/point-intro";

const PointIntroScene = () => <PointIntro title="Introducing Acme 2.0" accent="#3B5BFD" />;

export const RemotionRoot = () => (
  <Composition
    id="PointIntro"
    component={PointIntroScene}
    durationInFrames={420}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A colored point appears alone, breathes, then glides to the end of the line while the headline is written word by word and the point settles as its full stop. A grey subline fades in last. Pass `title` and `subline` for your own announcement; it ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"Introducing remocn 2.0\"",
      description: "The headline, written out word by word. The point lands after it.",
    },
    {
      name: "subline",
      type: "string",
      default: "\"Animated components for Remotion. Free and open source.\"",
      description: "Small grey line under the headline.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Colour of the point.",
    },
    {
      name: "stagger",
      type: "number",
      default: "13",
      description: "Frames between words as the point writes them.",
    },
    {
      name: "soloScale",
      type: "number",
      default: "2.1",
      description: "How much larger the point is while it is alone on the stage, before it leads the line.",
    },
    {
      name: "ink",
      type: "string",
      description: "Headline color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Figtree\"",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"light\"",
      description: "Colour scheme; ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier; above 1 plays faster.",
    },
  ]}
/>