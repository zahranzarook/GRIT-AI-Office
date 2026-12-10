## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LaunchDate } from "../lib/remocn/remocn/launch-date";

const LaunchDateScene = () => (
  <LaunchDate
    date={{ month: 10, day: 30, year: 2026 }}
    label="Coming soon"
    order="month-day"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="LaunchDate"
    component={LaunchDateScene}
    durationInFrames={390}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A calendar month draws itself line by line and the days sweep on until the launch day lights up. The camera pushes in, a ring is drawn around that day, and the day glides into a large lockup where the ring becomes the full stop between day and month. A label fades in underneath. Pass `date` as month, day and year, `label` and `order`. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "date",
      type: "LaunchDateValue",
      default: "{ month: 10, day: 30, year: 2026 }",
      description: "Launch date as month (1-12), day and year. Month and day are clamped to valid values.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Coming soon\"",
      description: "Short line under the lockup.",
    },
    {
      name: "order",
      type: "\"month-day\" | \"day-month\"",
      default: "\"month-day\"",
      description: "\"month-day\" renders 10.30, \"day-month\" renders 30.10.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Colour of the ring, glow and highlights around the launch day.",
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
      name: "fontFamily",
      type: "string",
      default: "\"Sora\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "300",
      description: "Weight of the day numbers and the date lockup.",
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
      description: "Playback speed multiplier; 1 is the designed pace.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark.",
    },
  ]}
/>