## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MacroTabName } from "../lib/remocn/remocn/macro-tab-name";

const MacroTabNameScene = () => (
  <MacroTabName
    name="Launch Assets"
    path={["Marketing", "Launch week"]}
    docMeta="Edited 2 min ago · 14 files"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="MacroTabName"
    component={MacroTabNameScene}
    durationInFrames={216}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The camera starts in macro on a document tab. A cursor clicks it, the `name` types in character by character, a brief spinner shows the save, and the tab resolves into the finished title over a breadcrumb and meta line. Pass your own `name`, `path` and `docMeta`; it ships light and dark through `theme`.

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
      default: "\"#3B5BFD\"",
      description: "Accent color for the focus ring and spinner.",
    },
    {
      name: "name",
      type: "string",
      default: "\"Launch Assets\"",
      description: "Text typed into the tab, also the resolved document title.",
    },
    {
      name: "neighbors",
      type: "string[]",
      default: "[\"Changelog\", \"Pricing\"]",
      description: "Names of the sibling tabs shown to the left; last two used.",
    },
    {
      name: "path",
      type: "string[]",
      default: "[\"Marketing\", \"Launch week\"]",
      description: "Breadcrumb segments shown above the document title.",
    },
    {
      name: "docMeta",
      type: "string",
      default: "\"Edited 2 min ago · 14 files\"",
      description: "Meta line under the title, such as last edited time.",
    },
    {
      name: "docBody",
      type: "string[]",
      description: "Body lines of the document; portrait shows all, landscape the first.",
    },
    {
      name: "placeholder",
      type: "string",
      default: "\"Untitled\"",
      description: "Tab and title text before the name resolves.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between typed letters.",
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
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Inter Tight\"",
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
  ]}
/>