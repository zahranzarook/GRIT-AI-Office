## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ModuleCount } from "../lib/remocn/remocn/module-count";

const ModuleCountScene = () => <ModuleCount value={120} suffix="+" label="Scenes snapped to one grid" />;

export const RemotionRoot = () => (
  <Composition
    id="ModuleCount"
    component={ModuleCountScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A five-row block-pixel number snaps through a series of stepped values on a faint grid, each step morphing the modules, then locks on the final figure while a short caption fades in word by word. Pass `value`, optional `prefix` and `suffix`, and `label`; `steps` sets how many readings it snaps through. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "48",
      description: "The number the count snaps to.",
    },
    {
      name: "from",
      type: "number",
      default: "0",
      description: "Starting number of the first reading.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"\"",
      description: "Text before the number, such as a currency sign.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"\"",
      description: "Text after the number.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Scenes, every one snapped to a single grid\"",
      description: "Caption that fades in word by word.",
    },
    {
      name: "steps",
      type: "number",
      default: "11",
      description: "How many stepped readings the count passes through.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the digit modules; defaults to the theme accent.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage background color; overrides the theme ground.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Archivo\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "450",
      description: "Weight of the label, set on the variable font's weight axis.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between label words as they rise in.",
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
      description: "Playback speed multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>