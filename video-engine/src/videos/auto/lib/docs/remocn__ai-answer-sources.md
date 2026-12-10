## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { AiAnswerSources } from "../lib/remocn/remocn/ai-answer-sources";

const AiAnswerSourcesScene = () => (
  <AiAnswerSources
    brand="atlas"
    query="How do I cut my cloud bill?"
    theme="dark"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="AiAnswerSources"
    component={AiAnswerSourcesScene}
    durationInFrames={838}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A question types into a search box and submits, a short thinking sequence runs, then the answer streams in with numbered citations and source chips. A cursor hovers a citation and clicks it, and a panel of the cited sources slides open. Pass `query`, `answer`, `sources`, `related`, and `brand` to make it yours; it ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "query",
      type: "string",
      default: "\"What is the fastest way to make a launch video?\"",
      description: "The question typed into the search box.",
    },
    {
      name: "sources",
      type: "AnswerSource[]",
      default: "DEFAULT_SOURCES",
      description: "Source cards: site, title, optional snippet and color.",
    },
    {
      name: "answer",
      type: "AnswerBlock[]",
      default: "DEFAULT_ANSWER",
      description: "Answer blocks: paragraphs, headings and bullet lists with [n] citations.",
    },
    {
      name: "related",
      type: "string[]",
      default: "DEFAULT_RELATED",
      description: "Follow-up questions shown under the answer.",
    },
    {
      name: "brand",
      type: "string",
      default: "\"sift\"",
      description: "Product name shown in the app header.",
    },
    {
      name: "placeholder",
      type: "string",
      default: "\"Ask anything\"",
      description: "Placeholder in the empty search box.",
    },
    {
      name: "searchLabel",
      type: "string",
      default: "\"Searching the web\"",
      description: "Label of the first research step.",
    },
    {
      name: "followUpPlaceholder",
      type: "string",
      default: "\"Ask a follow-up\"",
      description: "Placeholder in the follow-up bar under the answer.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#20808D\"",
      description: "Accent color for citations and highlights.",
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
      default: "\"Geist\"",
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
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Light or dark interface.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Gradient shader preset for the background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the shader preset parameters.",
    },
  ]}
/>