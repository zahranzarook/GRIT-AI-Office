## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { HomeWidget } from "../lib/remocn/remocn/home-widget";

const HomeWidgetScene = () => (
  <HomeWidget
    appName="Acme"
    widgetName="Renders"
    size="medium"
    bars={[42, 58, 36, 70, 64, 88, 76]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="HomeWidget"
    component={HomeWidgetScene}
    durationInFrames={580}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The home screen icons jiggle, the plus opens a widget gallery, the cursor picks a size and the widget lands on the page. Its headline number then counts up and the last bar grows live. Set `size` to `small` or `medium`, `stat` for the number and `bars` for the week; `lines` are the three captions beside the phone. Ships light (daytime wallpaper) and dark (dusk).

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "appName",
      type: "string",
      default: "\"remocn\"",
      description: "Name on the placed app icon",
    },
    {
      name: "widgetName",
      type: "string",
      default: "\"Renders\"",
      description: "Widget name in the gallery",
    },
    {
      name: "widgetDescription",
      type: "string",
      default: "\"Track renders and views at a glance.\"",
      description: "Description line under the widget in the gallery",
    },
    {
      name: "size",
      type: "\"small\" | \"medium\"",
      default: "\"medium\"",
      description: "Widget size picked in the gallery",
    },
    {
      name: "stat",
      type: "{ label: string; from: number; to: number; delta: string }",
      description: "Headline stat: label, count-up range and delta text",
    },
    {
      name: "bars",
      type: "number[]",
      default: "[42, 58, 36, 70, 64, 88, 76]",
      description: "Seven daily values; the last bar grows live",
    },
    {
      name: "searchLabel",
      type: "string",
      default: "\"Search Widgets\"",
      description: "Search field at the top of the widget gallery.",
    },
    {
      name: "addLabel",
      type: "string",
      default: "\"Add Widget\"",
      description: "Button that drops the widget on the home screen.",
    },
    {
      name: "doneLabel",
      type: "string",
      default: "\"Done\"",
      description: "Button that leaves edit mode.",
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
      name: "fontFamily",
      type: "string",
      default: "\"Onest\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      default: "\"light\"",
      description: "Light or dark palette",
    },
    {
      name: "lines",
      type: "[string, string, string]",
      description: "Three captions beside the phone, one per beat",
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
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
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