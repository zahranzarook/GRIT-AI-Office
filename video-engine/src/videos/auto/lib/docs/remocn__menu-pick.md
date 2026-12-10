## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MenuPick } from "../lib/remocn/remocn/menu-pick";

const MenuPickScene = () => (
  <MenuPick
    prompt="Choose your launch"
    options={["Keyframe every beat", "Wait on an agency", "Install the scenes"]}
    pick={2}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="MenuPick"
    component={MenuPickScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A panel appears with a `prompt` and a list of `options`. A selection bar hops between rows, confirms with a quick blink on the `pick` row, and the other rows dim. Pass your own `prompt`, `options` and a zero-based `pick`; it ships light and dark through `theme`. Use `speed` to slow or quicken the hops.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "prompt",
      type: "string",
      default: "\"Choose your launch\"",
      description: "Heading shown at the top of the menu.",
    },
    {
      name: "options",
      type: "string[]",
      description: "Menu rows. Each is one line of text.",
    },
    {
      name: "pick",
      type: "number",
      default: "2",
      description: "Zero-based index of the row that gets selected.",
    },
    {
      name: "backLabel",
      type: "string",
      default: "\"Back\"",
      description: "Hint next to the B key in the footer.",
    },
    {
      name: "selectLabel",
      type: "string",
      default: "\"Select\"",
      description: "Hint next to the A key in the footer.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between rows as the menu builds.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#E60012\"",
      description: "Color of the selection bar.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid background. Use 'transparent' to drop the ground.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Rubik\"",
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
      description: "Playback speed multiplier for the hops and blinks.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships light and dark.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Shader preset id for the animated background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Partial shader parameters that override the ground preset.",
    },
  ]}
/>