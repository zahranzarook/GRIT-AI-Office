## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LevelUp } from "../lib/remocn/remocn/level-up";

const LevelUpScene = () => (
  <LevelUp level={41} title="LEVEL UP" stat={{ label: "Render speed", value: 40, suffix: "%" }} />
);

export const RemotionRoot = () => (
  <Composition
    id="LevelUp"
    component={LevelUpScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The XP bar builds, XP chips fly into it one by one until it maxes out and collapses, then the title erupts with rays and a shockwave and the level digit rolls to the next number. A stat line ticks up last. Pass `level`, `startXp`, `maxXp`, `chips` (they should add up to `maxXp - startXp`), `title` and `stat`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "level",
      type: "number",
      default: "41",
      description: "Level before the level-up. The new level is this plus one.",
    },
    {
      name: "startXp",
      type: "number",
      default: "2800",
      description: "XP already in the bar when the shot opens.",
    },
    {
      name: "maxXp",
      type: "number",
      default: "4000",
      description: "XP needed to reach the next level.",
    },
    {
      name: "chips",
      type: "number[]",
      default: "[120, 240, 180, 300, 360]",
      description: "One chip per entry, each flying XP into the bar.",
    },
    {
      name: "title",
      type: "string",
      default: "\"LEVEL UP\"",
      description: "Big call that erupts when the bar maxes out.",
    },
    {
      name: "stat",
      type: "{ label: string; value: number; suffix?: string }",
      description: "Stat line that ticks up at the end, with label, value and optional suffix.",
    },
    {
      name: "barLabel",
      type: "string",
      default: "\"EXPERIENCE\"",
      description: "Caption under the XP bar.",
    },
    {
      name: "maxLabel",
      type: "string",
      default: "\"MAX\"",
      description: "Shown under the bar once it is full.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"XP\"",
      description: "Unit after the XP counter and on the flying chips.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for highlights and small marks.",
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
      default: "\"Chakra Petch\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      description: "Color theme, \"dark\" or \"light\".",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>