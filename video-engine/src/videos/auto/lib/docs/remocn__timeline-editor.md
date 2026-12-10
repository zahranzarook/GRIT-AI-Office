## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TimelineEditor } from "../lib/remocn/remocn/timeline-editor";

const TimelineEditorScene = () => (
  <TimelineEditor
    projectName="Launch video"
    title="Meet Acme"
    audioName="soundtrack.wav"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="TimelineEditor"
    component={TimelineEditorScene}
    durationInFrames={720}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A video editor window drops up to three `clips` onto the V1 track one by one, then a `title` clip onto V2 and an `audioName` clip onto A1. A playhead scrubs through the monitor, then the cursor clicks Export and a progress panel finishes on Export complete. Pass `clips` (name, seconds, built-in scene), `projectName`, `title` and `audioName`. Ships dark by default and light.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "clips",
      type: "EditorClip[]",
      default: "DEFAULT_CLIPS",
      description: "Up to three clips dragged onto V1: name, seconds, scene",
    },
    {
      name: "projectName",
      type: "string",
      default: "\"Launch video\"",
      description: "Project name in the title bar",
    },
    {
      name: "title",
      type: "string",
      default: "\"Meet remocn\"",
      description: "Text of the title clip that lands on V2",
    },
    {
      name: "audioName",
      type: "string",
      default: "\"soundtrack.wav\"",
      description: "Name of the audio clip that lands on A1",
    },
    {
      name: "tagline",
      type: "string",
      default: "\"Launch videos, built in code\"",
      description: "Tagline under the logo in the intro clip.",
    },
    {
      name: "headline",
      type: "string",
      default: "\"Ship your launch video\"",
      description: "Headline of the end-card clip.",
    },
    {
      name: "url",
      type: "string",
      default: "\"remocn.dev\"",
      description: "Link on the end-card clip's second button.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
    {
      name: "ground",
      type: "GshPresetId",
      description: "gradients.sh preset id for the backdrop shader",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the backdrop shader parameters",
    },
  ]}
/>