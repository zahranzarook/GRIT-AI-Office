## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { UrlBarCta } from "../lib/remocn/remocn/url-bar-cta";

const UrlBarCtaScene = () => (
  <UrlBarCta
    url="remocn.dev"
    headline="Ship your launch video this afternoon."
    cta="Browse components"
    image="/clip-thumb.jpg"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="UrlBarCta"
    component={UrlBarCtaScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A large address bar types the `url` with a suggestion list, presses Enter and docks into the toolbar of a browser window. The landing page then fades up with the `headline`, `body`, a `cta` button, an install `command` and a clip card. Pass your own `url`, `headline`, `body`, `cta` and `command`, an `image` for the clip card, or `children` to replace the page. The default clip image is a `staticFile` that only exists in the Remocn repo. It ships light and dark through `theme`. The length depends on the `url` length and `typingSpeed`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "url",
      type: "string",
      default: "\"remocn.dev\"",
      description: "Address typed into the bar.",
    },
    {
      name: "children",
      type: "React.ReactNode",
      description: "Custom page content. Replaces the built-in landing page.",
    },
    {
      name: "typingSpeed",
      type: "number",
      default: "1",
      description: "Typing speed multiplier for the address.",
    },
    {
      name: "showCursor",
      type: "boolean",
      default: "true",
      description: "Show the blinking text caret in the address bar.",
    },
    {
      name: "suggestionTitle",
      type: "string",
      default: "\"Launch videos from components\"",
      description: "Title shown on the first suggestion row.",
    },
    {
      name: "headline",
      type: "string",
      default: "\"Ship your launch video this afternoon.\"",
      description: "Headline of the landing page.",
    },
    {
      name: "body",
      type: "string",
      default: "\"Remotion components you install with one command and own the code.\"",
      description: "Body text under the headline.",
    },
    {
      name: "cta",
      type: "string",
      default: "\"Browse components\"",
      description: "Label of the primary button.",
    },
    {
      name: "command",
      type: "string",
      default: "\"npx shadcn add remocn/zoom-blur\"",
      description: "Install command shown on the page.",
    },
    {
      name: "image",
      type: "string",
      description: "Image shown in the clip card. Defaults to a repo-only file.",
    },
    {
      name: "clipName",
      type: "string",
      default: "\"Zoom Blur\"",
      description: "Name shown on the clip card.",
    },
    {
      name: "navLinks",
      type: "string[]",
      description: "Links in the built-in page's nav bar.",
    },
    {
      name: "navCta",
      type: "string",
      default: "\"Get started\"",
      description: "Button at the right of the built-in page's nav bar.",
    },
    {
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Color scheme. Ships light and dark.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the button and highlights.",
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
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn wordmark in the built-in page's nav bar.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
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
      name: "ground",
      type: "GshPresetId",
      description: "Shader preset id for the animated background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Partial shader parameters that override the ground preset.",
    },
  ]}
/>