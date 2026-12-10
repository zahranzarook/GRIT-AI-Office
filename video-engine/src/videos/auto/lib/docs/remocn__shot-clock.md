## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ShotClock } from "../lib/remocn/remocn/shot-clock";

const ShotClockScene = () => (
  <ShotClock
    from={24}
    title="Shipped"
    subtitle="at the buzzer"
    period="Q4 · 00:24"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ShotClock"
    component={ShotClockScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A large shot clock drops in with a light bar above and a possession bar below. Whole seconds tick down, the clock turns red at the tenths threshold and counts tenths, and at 0.0 the frame flashes and the light stays lit. The clock then shrinks upward and the title and subtitle slam in. Pass `from`, `title`, `subtitle`, `label` and `period`. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "from",
      type: "number",
      default: "24",
      description: "Seconds on the clock when it starts. Whole seconds, then tenths below `tenthsBelow`.",
    },
    {
      name: "tenthsBelow",
      type: "number",
      default: "5",
      description: "Below this many seconds the clock shows tenths and turns red.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Shipped\"",
      description: "The big word that slams in at the buzzer. Set in caps.",
    },
    {
      name: "subtitle",
      type: "string",
      default: "\"at the buzzer\"",
      description: "The line under it.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Shot clock\"",
      description: "Small label over the clock, left.",
    },
    {
      name: "period",
      type: "string",
      default: "\"Q4 · 00:24\"",
      description: "Small label over the clock, right.",
    },
    {
      name: "tick",
      type: "number",
      default: "2.6",
      description: "Frames per whole-second tick.",
    },
    {
      name: "hold",
      type: "number",
      default: "6",
      description: "Frames the 0.0 holds at the buzzer before the clock shrinks away.",
    },
    {
      name: "alarm",
      type: "string",
      default: "\"#FF4433\"",
      description: "Colour of the last seconds and the buzzer light.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "The live marker next to the period label.",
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
      default: "\"Azeret Mono\"",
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
      default: "\"dark\"",
      description: "Ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier; 1 is the designed pace.",
    },
  ]}
/>