## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RadarCompare } from "../lib/remocn/remocn/radar-compare";

const RadarCompareScene = () => (
  <RadarCompare
    axes={["Speed", "Docs", "Price", "Support", "Polish", "Fit"]}
    brandLabel="remocn"
    caption="Strong on every axis."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="RadarCompare"
    component={RadarCompareScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A radar grid appears and the competitor outline draws and fills. The brand polygon then springs out axis by axis over it, the chart slides left and the brand name, competitor name and a caption appear on the right. Pass `axes` with matching `competitor` and `brand` values from 0 to 1, plus `brandLabel`, `competitorLabel` and `caption`. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "axes",
      type: "string[]",
      default: "DEFAULT_AXES",
      description: "Axis names around the radar. Up to eight are used, minimum three.",
    },
    {
      name: "competitor",
      type: "number[]",
      default: "DEFAULT_COMPETITOR",
      description: "Competitor values from 0 to 1, one per axis.",
    },
    {
      name: "brand",
      type: "number[]",
      default: "DEFAULT_BRAND",
      description: "Brand values from 0 to 1, one per axis.",
    },
    {
      name: "brandLabel",
      type: "string",
      default: "\"remocn\"",
      description: "Name of your product in the side panel.",
    },
    {
      name: "competitorLabel",
      type: "string",
      default: "\"Kitebase\"",
      description: "Name of the competitor in the side panel.",
    },
    {
      name: "caption",
      type: "string",
      description: "Optional line of text under the names.",
    },
    {
      name: "stagger",
      type: "number",
      default: "1.8",
      description: "Frames between brand vertices growing out.",
    },
    {
      name: "rings",
      type: "number",
      default: "4",
      description: "Number of grid rings.",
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
      description: "Highlight colour of the brand polygon.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier; 1 is the designed pace.",
    },
  ]}
/>