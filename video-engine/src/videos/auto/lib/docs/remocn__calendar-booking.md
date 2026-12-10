## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { CalendarBooking } from "../lib/remocn/remocn/calendar-booking";

const CalendarBookingScene = () => (
  <CalendarBooking
    host={{ name: "Maya Chen", initials: "MC" }}
    day={18}
    pick="10:30am"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="CalendarBooking"
    component={CalendarBookingScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A scheduling card shows the host, event details and a month grid; the cursor picks a `day`, then a time slot, and presses Confirm, which morphs the card into a scheduled confirmation with a drawn check and detail rows. Pass `host`, `event`, `slots`, `pick` and `day` for your own flow. Ships light and dark.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "host",
      type: "BookingHost",
      default: "DEFAULT_HOST",
      description: "Host name, optional email and avatar initials",
    },
    {
      name: "event",
      type: "BookingEvent",
      description: "Event details: title, durations, location, month and weekday offsets",
    },
    {
      name: "slots",
      type: "string[]",
      default: "DEFAULT_SLOTS",
      description: "Time slots shown after picking a day, e.g. '10:30am'",
    },
    {
      name: "pick",
      type: "string",
      description: "Slot the cursor picks; defaults to 10:30am",
    },
    {
      name: "day",
      type: "number",
      default: "18",
      description: "Day of the month the cursor picks",
    },
    {
      name: "confirmLabel",
      type: "string",
      default: "\"Confirm\"",
      description: "Label of the button the picked slot splits into.",
    },
    {
      name: "sentLabel",
      type: "string",
      default: "\"Invite sent to your inbox\"",
      description: "Line next to the check once the booking is made.",
    },
    {
      name: "bookedLabel",
      type: "string",
      default: "\"You’re booked with\"",
      description: "Confirmation headline, followed by the host's first name.",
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
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Light or dark palette",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "gradients.sh preset id for the backdrop shader",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the backdrop shader parameters",
    },
  ]}
/>