## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { VoiceAgent } from "../lib/remocn/remocn/voice-agent";

const VoiceAgentScene = () => (
  <VoiceAgent
    agentName="Ava"
    callerName="Maya Chen"
    summaryStatus="Booked"
    accent="#3B5BFD"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="VoiceAgent"
    component={VoiceAgentScene}
    durationInFrames={680}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A call window opens with live speaking bars for the agent and the caller. Turns stream word by word, one is interrupted mid-sentence, a tool call runs and resolves, the call ends and a summary card lands. Pass your own `turns`, names and `summary` rows to retell the call. It ships light and dark through the `theme` prop.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "agentName",
      type: "string",
      default: "\"Ava\"",
      description: "Name of the voice agent shown in the call header.",
    },
    {
      name: "agentRole",
      type: "string",
      default: "\"Fernway concierge\"",
      description: "Short role line under the agent name.",
    },
    {
      name: "callerName",
      type: "string",
      default: "\"Maya Chen\"",
      description: "Name of the person on the other end of the call.",
    },
    {
      name: "callerLine",
      type: "string",
      default: "\"+1 (415) ••• 0192\"",
      description: "Caller phone line or subtitle under the caller name.",
    },
    {
      name: "turns",
      type: "VoiceTurn[]",
      default: "DEFAULT_TURNS",
      description: "Ordered transcript turns: speaker, text, optional interruption point and tool call.",
    },
    {
      name: "summaryTitle",
      type: "string",
      default: "\"Call summary\"",
      description: "Heading of the summary card shown after the call.",
    },
    {
      name: "summaryStatus",
      type: "string",
      default: "\"Booked\"",
      description: "Green status word next to the summary title.",
    },
    {
      name: "endLabel",
      type: "string",
      default: "\"End call\"",
      description: "Label of the red button while the call is live.",
    },
    {
      name: "summary",
      type: "VoiceSummaryRow[]",
      default: "DEFAULT_SUMMARY",
      description: "Label and value rows on the summary card; `mono` sets monospace values.",
    },
    {
      name: "startSeconds",
      type: "number",
      default: "41",
      description: "Seconds already on the call clock when the clip starts.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2.4",
      description: "Frames between spoken words; punctuation adds a short pause on top.",
    },
    {
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Light or dark window styling.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the agent and active states.",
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
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Gradient shader preset id for the background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the shader preset parameters.",
    },
  ]}
/>