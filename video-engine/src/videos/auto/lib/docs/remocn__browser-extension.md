## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { BrowserExtension } from "../lib/remocn/remocn/browser-extension";

const BrowserExtensionScene = () => (
  <BrowserExtension
    title="Why small teams ship faster"
    extensionName="Acme"
    collection="Reading list"
    saveLabel="Save to Acme"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="BrowserExtension"
    component={BrowserExtensionScene}
    durationInFrames={400}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A browser window shows an article; the cursor clicks the extension icon, a popup reads the page, three passages are highlighted, a bullet summary fills in and the save button files it into a collection, ending with a toast. Pass `title`, `paragraphs`, `highlights` (text fragments that appear inside the paragraphs), `summary` and `extensionName` for your own story. Ships light and dark.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "url",
      type: "string",
      default: "\"quarry.blog/notes/why-small-teams-ship-faster\"",
      description: "Address shown in the browser bar",
    },
    {
      name: "siteName",
      type: "string",
      default: "\"Quarry Journal\"",
      description: "Site name in the page header",
    },
    {
      name: "kicker",
      type: "string",
      default: "\"Notes · 6 min read\"",
      description: "Small label above the article title",
    },
    {
      name: "title",
      type: "string",
      default: "\"Why small teams ship faster\"",
      description: "Article headline",
    },
    {
      name: "dek",
      type: "string",
      default: "\"On the short loop between a decision and a deploy.\"",
      description: "Subheading under the headline",
    },
    {
      name: "author",
      type: "string",
      default: "\"Priya Raman\"",
      description: "Article author name",
    },
    {
      name: "date",
      type: "string",
      default: "\"Oct 14, 2026\"",
      description: "Article date label",
    },
    {
      name: "paragraphs",
      type: "string[]",
      default: "DEFAULT_PARAGRAPHS",
      description: "Article body paragraphs",
    },
    {
      name: "highlights",
      type: "string[]",
      default: "DEFAULT_HIGHLIGHTS",
      description: "Text fragments inside the paragraphs that get highlighted",
    },
    {
      name: "summary",
      type: "string[]",
      default: "DEFAULT_SUMMARY",
      description: "Bullet points the extension writes in its popup",
    },
    {
      name: "extensionName",
      type: "string",
      default: "\"remocn\"",
      description: "Name shown in the extension popup",
    },
    {
      name: "collection",
      type: "string",
      default: "\"Reading list\"",
      description: "Name of the list the summary is saved to",
    },
    {
      name: "saveLabel",
      type: "string",
      default: "\"Save to remocn\"",
      description: "Label on the save button",
    },
    {
      name: "summaryLabel",
      type: "string",
      default: "\"Summary\"",
      description: "Heading over the summary in the popup.",
    },
    {
      name: "readingLabel",
      type: "string",
      default: "\"Reading page\"",
      description: "Status line while the extension reads the page.",
    },
    {
      name: "openLabel",
      type: "string",
      default: "\"Open\"",
      description: "Button label in the saved toast.",
    },
    {
      name: "highlightColor",
      type: "string",
      description: "Highlight color; defaults to a tint of the accent",
    },
    {
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Light or dark palette",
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
      default: "\"Instrument Sans\"",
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