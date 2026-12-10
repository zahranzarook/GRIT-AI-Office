## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SoldOut } from "../lib/remocn/remocn/sold-out";

const SoldOutScene = () => <SoldOut stock={64} unit="LEFT" stamp="SOLD OUT" tail="every launch." />;

export const RemotionRoot = () => (
  <Composition
    id="SoldOut"
    component={SoldOutScene}
    durationInFrames={310}
    fps={60}
    width={1280}
    height={720}
  />
);
```

'128 LEFT' punches in, the reels race down to ten, then tick down hard with a LOW STOCK flash and red figures. At zero the diagonal band slams across with the stamp, and a subline rises. Pass `stock`, `unit`, `stamp`, `lead` and `tail`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "stock",
      type: "number",
      default: "128",
      description: "Stock when the shot opens; it races down to zero.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"LEFT\"",
      description: "Word after the counter.",
    },
    {
      name: "warning",
      type: "string",
      default: "\"LOW STOCK\"",
      description: "Tag that flashes once the stock hits ten.",
    },
    {
      name: "stamp",
      type: "string",
      default: "\"SOLD OUT\"",
      description: "Set huge on the diagonal band at zero.",
    },
    {
      name: "lead",
      type: "string",
      default: "\"Restocking:\"",
      description: "Subline lead, in the grotesk.",
    },
    {
      name: "tail",
      type: "string",
      default: "\"every launch.\"",
      description: "Subline accent, in the serif italic.",
    },
    {
      name: "hold",
      type: "number",
      default: "6",
      description: "Frames \"0\" holds before the band slams in.",
    },
    {
      name: "angle",
      type: "number",
      default: "-11",
      description: "Tilt of the band, in degrees.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark ground; ships both.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
    {
      name: "accent",
      type: "string",
      description: "Unused; kept for API parity, the band uses a fixed chrome gradient.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color of the counter and subline; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Archivo\"",
      description: "Typeface for the counter, stamp and subline lead; the subline accent keeps its serif. Load the font in your project first.",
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
  ]}
/>