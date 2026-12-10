## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { NotificationAvalanche } from "../lib/remocn/remocn/notification-avalanche";

const NotificationAvalancheScene = () => (
  <NotificationAvalanche
    clearLabel="All caught up."
    total={128}
    counterLabel="unread before 10 am"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="NotificationAvalanche"
    component={NotificationAvalancheScene}
    durationInFrames={250}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Notification cards drop onto a phone lock screen at an accelerating pace while an unread counter climbs to `total`. A swipe groups them into one stack, then the screen clears to `clearLabel` with a check and `clearSubLabel`. Pass `notifications` (app, title, body, color), `clearLabel` and `total` to retell your inbox, and set `surface` to `desktop` for a laptop layout. The default `wallpaper` is a file that only exists in the Remocn repo, so pass your own image URL. Ships light and dark.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "notifications",
      type: "AvalancheNotification[]",
      default: "DEFAULT_NOTIFICATIONS",
      description: "Notification cards in arrival order: app, title, body, color",
    },
    {
      name: "clearLabel",
      type: "string",
      default: "\"All caught up.\"",
      description: "Headline shown once everything is cleared",
    },
    {
      name: "clearSubLabel",
      type: "string",
      default: "\"remocn sorted 128 notifications\"",
      description: "Line under the clear headline",
    },
    {
      name: "total",
      type: "number",
      default: "128",
      description: "Final value of the runaway unread counter",
    },
    {
      name: "counterLabel",
      type: "string",
      default: "\"unread before 10 am\"",
      description: "Caption under the counter beside the phone",
    },
    {
      name: "surface",
      type: "\"phone\" | \"desktop\"",
      default: "\"phone\"",
      description: "Device frame: phone or desktop",
    },
    {
      name: "wallpaper",
      type: "string",
      default: "staticFile(\"reel/reel-1.jpg\")",
      description: "Wallpaper image URL behind the notifications",
    },
    {
      name: "date",
      type: "string",
      default: "\"Tuesday 9 January\"",
      description: "Date line on the lock screen.",
    },
    {
      name: "time",
      type: "string",
      default: "\"9:41\"",
      description: "Clock on the lock screen.",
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
      default: "\"Hanken Grotesk\"",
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