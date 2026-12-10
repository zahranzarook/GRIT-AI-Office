## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PhoneTrio } from "../lib/remocn/remocn/phone-trio";

const PhoneTrioScene = () => (
  <PhoneTrio
    name="Ines Marlow"
    role="Motion designer"
    headline="Driven by motion, obsessed with the"
    accentWord="seamless."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="PhoneTrio"
    component={PhoneTrioScene}
    durationInFrames={264}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Three phones rise one after another: a profile card with `name`, `handle`, `role` and `skills`, a photo feed that scrolls, and a third that receives a `liveLabel` banner as the trio fans forward. The headline joins `headline` with an accent-colored `accentWord`. Ships dark by default and light. The default `images` are files that only exist in the Remocn repo, so pass your own photo URLs.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#ff5a36\"",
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
      default: "\"Manrope\"",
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
      name: "name",
      type: "string",
      default: "\"Ines Marlow\"",
      description: "Profile name on the first phone",
    },
    {
      name: "handle",
      type: "string",
      default: "\"ines.marlow\"",
      description: "Profile handle under the name",
    },
    {
      name: "role",
      type: "string",
      default: "\"Motion designer\"",
      description: "Role line under the name",
    },
    {
      name: "headline",
      type: "string",
      default: "\"Driven by motion, obsessed with the\"",
      description: "Headline text before the accent word",
    },
    {
      name: "accentWord",
      type: "string",
      default: "\"seamless.\"",
      description: "Last word of the headline, set in the accent color",
    },
    {
      name: "images",
      type: "string[]",
      description: "Photo URLs for the feed; defaults exist only in the Remocn repo",
    },
    {
      name: "skills",
      type: "string[]",
      default: "[\"Motion\", \"Sound\", \"Web\"]",
      description: "Skill chips shown on the profile",
    },
    {
      name: "liveLabel",
      type: "string",
      default: "\"Portfolio is live\"",
      description: "Text of the banner that drops in near the end",
    },
    {
      name: "workTitle",
      type: "string",
      default: "\"Selected work\"",
      description: "Large heading on the middle phone's work screen.",
    },
    {
      name: "ctaLabel",
      type: "string",
      default: "\"Open for projects\"",
      description: "Call to action at the bottom of the about screen.",
    },
    {
      name: "followLabel",
      type: "string",
      default: "\"Follow\"",
      description: "Primary button on the profile screen.",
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