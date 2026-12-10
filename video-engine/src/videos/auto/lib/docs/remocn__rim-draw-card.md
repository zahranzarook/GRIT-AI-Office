## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RimDrawCard } from "../lib/remocn/remocn/rim-draw-card";

const RimDrawCardScene = () => (
  <RimDrawCard
    line="Just tell it once."
    command="/brand-voice"
    title="Brand voice"
    uses={["Launch posts", "Changelog", "Release emails"]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="RimDrawCard"
    component={RimDrawCardScene}
    durationInFrames={276}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A headline `line` and a slash `command` chip lead in, then a beam of light draws around a card's rim. The card fills with a title, a field that types the `instructions`, usage chips and a preview, and the save button presses to show `done`. Pass your own `line`, `command`, `title`, `instructions` and `uses`; it ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships light and dark.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the drawn rim light. Defaults depend on theme.",
    },
    {
      name: "primary",
      type: "string",
      description: "Color of the save button. Defaults depend on theme.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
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
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "line",
      type: "string",
      default: "\"Just tell it once.\"",
      description: "Headline shown beside the card.",
    },
    {
      name: "command",
      type: "string",
      default: "\"/brand-voice\"",
      description: "Slash command shown in the chip.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Brand voice\"",
      description: "Card title.",
    },
    {
      name: "subtitle",
      type: "string",
      default: "\"Used every time you write launch copy.\"",
      description: "Line of text under the card title.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Instructions\"",
      description: "Label above the instructions field.",
    },
    {
      name: "instructions",
      type: "string",
      default: "\"Short, calm sentences. Name the feature first, then what it saves you.\"",
      description: "Text that types into the field.",
    },
    {
      name: "action",
      type: "string",
      default: "\"Save skill\"",
      description: "Label of the save button.",
    },
    {
      name: "limit",
      type: "number",
      default: "600",
      description: "Character limit shown beside the field.",
    },
    {
      name: "done",
      type: "string",
      default: "\"Saved\"",
      description: "Label the button shows after the press.",
    },
    {
      name: "cancelLabel",
      type: "string",
      default: "\"Cancel\"",
      description: "Label of the secondary button next to the action.",
    },
    {
      name: "placeholder",
      type: "string",
      default: "\"Describe how this skill should write\"",
      description: "Hint in the field before the instructions start typing.",
    },
    {
      name: "typeRate",
      type: "number",
      default: "2.2",
      description: "Characters typed per frame in the instructions field.",
    },
    {
      name: "uses",
      type: "string[]",
      description: "Chips listing where the saved item is used.",
    },
    {
      name: "preview",
      type: "string",
      default: "\"Scenes now render three times faster. Ship the reel tonight.\"",
      description: "Sample output text shown in the preview box.",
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
  ]}
/>