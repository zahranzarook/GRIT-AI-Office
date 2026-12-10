## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TimeBreakdown } from "../lib/remocn/remocn/time-breakdown";

const TimeBreakdownScene = () => (
  <TimeBreakdown
    title="Where the time goes"
    caption="less time per video"
    before={[
      { label: "Editing", value: 62 },
      { label: "Rendering", value: 24 },
      { label: "Export", value: 14 },
    ]}
    after={[
      { label: "Editing", value: 6 },
      { label: "Rendering", value: 24 },
      { label: "Export", value: 14 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="TimeBreakdown"
    component={TimeBreakdownScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A segmented bar splits into time blocks, then the slow segment collapses and the bar shrinks while the saved percentage counts up with its caption. Pass `before` and `after` as lists of segments (label and value), and set `title`, `beforeLabel`, `afterLabel` and `caption`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "before",
      type: "TimeSegment[]",
      default: "DEFAULT_BEFORE",
      description: "Segments of the original timeline, each with a label and value.",
    },
    {
      name: "after",
      type: "TimeSegment[]",
      default: "DEFAULT_AFTER",
      description: "Segments after the change; same labels, smaller values.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Where the time goes\"",
      description: "Small heading over the bar.",
    },
    {
      name: "beforeLabel",
      type: "string",
      default: "\"Before\"",
      description: "Label on the original bar.",
    },
    {
      name: "afterLabel",
      type: "string",
      default: "\"With remocn\"",
      description: "Label on the shortened bar.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"less time per video\"",
      description: "Line under the saved percentage.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Schibsted Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "radius",
      type: "number",
      default: "12",
      description: "Corner radius of the bar, in px at 720p.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between characters of the hero figure as it rolls in.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the hero element.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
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
      default: "\"dark\"",
      description: "Dark or light palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier.",
    },
  ]}
/>