## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PromptToApp } from "../lib/remocn/remocn/prompt-to-app";

const PromptToAppScene = () => (
  <PromptToApp
    prompt="Build a landing page for Lumen, a candle shop"
    projectName="lumen-site"
    deployUrl="lumen.remocn.app"
    siteName="Lumen"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="PromptToApp"
    component={PromptToAppScene}
    durationInFrames={628}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A prompt types into a chat, the assistant thinks and streams a short plan, then writes each file while a site preview builds beside it. A cursor clicks deploy, and the live URL pops in. Pass `prompt`, `plan`, `files`, `projectName`, and `deployUrl` for the chat side, and `siteName`, `siteHeadline`, `siteBody`, `siteLinks`, and `pours` for the built-in sample page, or pass your own React as `children` to replace the preview. It ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "prompt",
      type: "string",
      default: "DEFAULT_PROMPT",
      description: "The request typed into the chat.",
    },
    {
      name: "plan",
      type: "string",
      default: "DEFAULT_PLAN",
      description: "The assistant's short plan streamed after the prompt.",
    },
    {
      name: "files",
      type: "string[]",
      description: "File names written one by one during the build.",
    },
    {
      name: "doneMessage",
      type: "string",
      default: "\"Fernway is ready. The booking button links to your reservations page.\"",
      description: "Message shown once all files are written.",
    },
    {
      name: "projectName",
      type: "string",
      default: "\"fernway-site\"",
      description: "Project name shown in the preview header.",
    },
    {
      name: "deployUrl",
      type: "string",
      default: "\"fernway.remocn.app\"",
      description: "Live URL shown after the deploy completes.",
    },
    {
      name: "siteName",
      type: "string",
      default: "\"Fernway\"",
      description: "Brand name on the sample site.",
    },
    {
      name: "siteEyebrow",
      type: "string",
      default: "\"Wine bar · Open late\"",
      description: "Small line above the sample site headline.",
    },
    {
      name: "siteHeadline",
      type: "string",
      default: "\"Natural wine, small plates, one long table.\"",
      description: "Headline of the sample site.",
    },
    {
      name: "siteBody",
      type: "string",
      default: "\"Low-intervention bottles and seasonal plates in the Mission. Walk-ins welcome until 10.\"",
      description: "Body copy of the sample site.",
    },
    {
      name: "siteLinks",
      type: "string[]",
      default: "[\"Menu\", \"Wine list\", \"Events\", \"Visit\"]",
      description: "Nav links on the sample site.",
    },
    {
      name: "pours",
      type: "AppPour[]",
      default: "DEFAULT_POURS",
      description: "Cards in the sample site grid: name, origin, price, tone.",
    },
    {
      name: "emptyTitle",
      type: "string",
      default: "\"What should we build?\"",
      description: "Heading of the empty chat before the prompt is sent.",
    },
    {
      name: "siteCta",
      type: "string",
      default: "\"Book a table\"",
      description: "Booking button in the sample site's nav and hero.",
    },
    {
      name: "poursTitle",
      type: "string",
      default: "\"Tonight’s pours\"",
      description: "Heading over the sample site's cards.",
    },
    {
      name: "children",
      type: "React.ReactNode",
      description: "Your own React content to replace the sample site.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Light or dark interface.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for buttons and highlights.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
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
      name: "ground",
      type: "GshPresetId",
      description: "Gradient shader preset for the background.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the shader preset parameters.",
    },
  ]}
/>