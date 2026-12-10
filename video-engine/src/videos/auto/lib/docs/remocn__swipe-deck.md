## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SwipeDeck } from "../lib/remocn/remocn/swipe-deck";

const SwipeDeckScene = () => (
  <SwipeDeck
    matchWith="Acme"
    initials="MC"
    lines={["Swipe right on what fits.", "Skip the rest.", "Install the match."]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SwipeDeck"
    component={SwipeDeckScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A phone shows a stack of cards: the cursor swipes the first right to like it, the second left to skip it and the third up to super-like it, then an It's a match modal pops in with two avatars, a heart and an Install button. Pass `cards` (title, meta, chips, and a `scene` or `src`), `matchWith` and `initials`; `lines` are the three captions beside the phone. Ships dark by default and light.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "cards",
      type: "SwipeCard[]",
      default: "DEFAULT_CARDS",
      description: "Deck cards; the first three are swiped, the fourth sits underneath",
    },
    {
      name: "matchWith",
      type: "string",
      default: "\"remocn\"",
      description: "Name shown in the match modal",
    },
    {
      name: "initials",
      type: "string",
      default: "\"MC\"",
      description: "Initials on the viewer avatar in the match modal",
    },
    {
      name: "lines",
      type: "[string, string, string]",
      description: "Three captions beside the phone, one per beat",
    },
    {
      name: "deckTitle",
      type: "string",
      default: "\"Discover\"",
      description: "Heading at the top of the app screen.",
    },
    {
      name: "matchTitle",
      type: "string",
      default: "\"It’s a match\"",
      description: "Headline of the match screen.",
    },
    {
      name: "ctaLabel",
      type: "string",
      default: "\"Install\"",
      description: "Label of the button next to the install command.",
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
      default: "\"Figtree\"",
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