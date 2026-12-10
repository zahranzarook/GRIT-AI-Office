## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ChaosToOrder } from "../lib/remocn/remocn/chaos-to-order";

const ChaosToOrderScene = () => (
  <ChaosToOrder
    items={["#launch-war-room", "Inbox", "Payment failed", "Standup in 2 min"]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ChaosToOrder"
    component={ChaosToOrderScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Windows, sticky notes and toast alerts drop onto the screen while an unread counter races up, then everything is pulled to the center and replaced by a clean issues tracker window. Pass `items` to relabel the chaos pieces in drop order, and `children` to replace the tracker with your own product window. Ships dark by default and light.

<PropsTable title="Props"
  rows={[
    {
      name: "items",
      type: "string[]",
      default: "DEFAULT_ITEMS",
      description: "Labels for the chaos pieces, in drop order",
    },
    {
      name: "children",
      type: "React.ReactNode",
      description: "Your own product window shown after the snap; defaults to an issues list",
    },
    {
      name: "workspace",
      type: "string",
      default: "\"remocn\"",
      description: "Workspace name in the built-in issues window.",
    },
    {
      name: "hold",
      type: "number",
      default: "56",
      description: "Frame the pile is pulled into the window; the chaos builds until then.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for highlights, buttons and progress",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color of the built-in issues window; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Inter\"",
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
      description: "Playback speed multiplier for the whole timeline",
    },
    {
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"dark\"",
      description: "Light or dark palette",
    },
  ]}
/>