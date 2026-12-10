## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MaxQ } from "../lib/remocn/remocn/max-q";

const MaxQScene = () => (
  <MaxQ velocity={1880} speedUnit="km/h" altitude={14.2} altitudeUnit="km" event="Max Q" />
);

export const RemotionRoot = () => (
  <Composition
    id="MaxQ"
    component={MaxQScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Labels and two figures rise in and race up together while a trajectory curve draws between them. At the peak a banner wipes across, a marker drops on the curve, and a status settles under the numbers. Pass `velocity`, `altitude`, their labels and units, `event` and `status`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "velocity",
      type: "number",
      default: "1880",
      description: "Left number at the end of the climb.",
    },
    {
      name: "altitude",
      type: "number",
      default: "14.2",
      description: "Right number at the end of the climb, shown with one decimal.",
    },
    {
      name: "speedLabel",
      type: "string",
      default: "\"Speed\"",
      description: "Label above the left number.",
    },
    {
      name: "speedUnit",
      type: "string",
      default: "\"km/h\"",
      description: "Unit shown after the left number.",
    },
    {
      name: "altitudeLabel",
      type: "string",
      default: "\"Altitude\"",
      description: "Label above the right number.",
    },
    {
      name: "altitudeUnit",
      type: "string",
      default: "\"km\"",
      description: "Unit shown after the right number.",
    },
    {
      name: "event",
      type: "string",
      default: "\"Max Q\"",
      description: "Banner text that flashes across at the peak.",
    },
    {
      name: "eventDetail",
      type: "string",
      default: "\"Maximum dynamic pressure\"",
      description: "Small line inside the banner. Pass an empty string to hide it.",
    },
    {
      name: "status",
      type: "string",
      default: "\"Nominal\"",
      description: "Status word that settles under the numbers at the end.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Vehicle dot on the trajectory and small marks.",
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
      default: "\"Barlow Condensed\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "bandHold",
      type: "number",
      default: "22",
      description: "Frames the event banner holds across the frame before it wipes out.",
    },
    {
      name: "clockStart",
      type: "number",
      default: "38",
      description: "Mission clock reading at the first frame, in seconds.",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color theme, \"dark\" or \"light\".",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>