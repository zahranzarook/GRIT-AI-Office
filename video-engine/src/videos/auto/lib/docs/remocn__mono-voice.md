## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MonoVoice } from "../lib/remocn/remocn/mono-voice";

const MonoVoiceScene = () => (
  <MonoVoice text={"Same script.\nA whole new\ndelivery."} highlight="delivery." />
);

export const RemotionRoot = () => (
  <Composition
    id="MonoVoice"
    component={MonoVoiceScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Lines rise in monospace, a sweep shifts each glyph into a proportional voice, and `highlight` grows large in the accent color. Pass `text` (newlines split lines) and `highlight`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      default: "\"Same script.\\nA whole new\\ndelivery.\"",
      description: "Lines separated by newlines",
    },
    {
      name: "highlight",
      type: "string",
      default: "\"delivery.\"",
      description: "Final word set large in the accent color",
    },
    {
      name: "voiceAt",
      type: "number",
      default: "28",
      description: "Frame the mono letters start finding their voice.",
    },
    {
      name: "stagger",
      type: "number",
      default: "4",
      description: "Frames between lines rising in.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color (any valid CSS color)",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Overrides the theme's stage color",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Inter Tight\"",
      description: "Typeface for the copy; a variable font with a wght axis. Load the font in your project first.",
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
      description: "Playback speed multiplier",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark palettes",
    },
  ]}
/>