## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { NeuralPulse } from "../lib/remocn/remocn/neural-pulse";

const NeuralPulseScene = () => (
  <NeuralPulse
    input="Make a launch film"
    output="remocn"
    accent="#3B5BFD"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="NeuralPulse"
    component={NeuralPulseScene}
    durationInFrames={460}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The prompt splits into tokens that fly into a network, nodes fire layer by layer, and the pulse resolves into a single output that traces the R mark and reveals the name. Pass `input` (up to five words) and `output`, and `logo` to replace the R. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "input",
      type: "string",
      default: "\"Make a launch film\"",
      description: "Prompt split on spaces into tokens, up to five.",
    },
    {
      name: "output",
      type: "string",
      default: "\"remocn\"",
      description: "What the network resolves to; Remocn renders the real logo.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Mark that replaces the R next to the output.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour for the mark and highlights; any CSS colour.",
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
      default: "\"Manrope\"",
      description: "Typeface for the output. Load the font in your project first.",
    },
    {
      name: "hop",
      type: "number",
      default: "15",
      description: "Frames the pulse takes to hop from one layer of the network to the next.",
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
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette and ground.",
    },
  ]}
/>