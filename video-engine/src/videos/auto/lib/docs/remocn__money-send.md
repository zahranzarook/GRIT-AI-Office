## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MoneySend } from "../lib/remocn/remocn/money-send";

const MoneySendScene = () => <MoneySend recipient="Sam Rivera" amount={85} currency="EUR" note="Concert tickets 🎟" />;

export const RemotionRoot = () => (
  <Composition
    id="MoneySend"
    component={MoneySendScene}
    durationInFrames={520}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A phone opens on a keypad where the amount is typed digit by digit, then the note is typed on the keyboard with an emoji picked from the suggestion bar. Send flies the payment off, a progress ring spins, and a Sent confirmation shows a receipt. Pass `recipient`, `amount`, `currency` and `note`, and `lines` for the headline beside the phone. It has a `theme` prop and ships light and dark (dark by default).

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "recipient",
      type: "string",
      default: "\"Maya Chen\"",
      description: "Full name; the first name is used in \"Sent to …\".",
    },
    {
      name: "amount",
      type: "number",
      default: "120",
      description: "Whole amount, typed digit by digit on the keypad.",
    },
    {
      name: "currency",
      type: "string",
      default: "\"USD\"",
      description: "ISO code, shown in the currency pill. USD, EUR, GBP and JPY get a symbol.",
    },
    {
      name: "note",
      type: "string",
      default: "\"Dinner 🍜\"",
      description: "Letters are typed on the keyboard; a trailing emoji is picked from the suggestion bar.",
    },
    {
      name: "lines",
      type: "[string, string, string]",
      description: "Three lines beside the phone: amount, note, sent.",
    },
    {
      name: "notePlaceholder",
      type: "string",
      default: "\"Add a note\"",
      description: "Placeholder of the note field.",
    },
    {
      name: "doneLabel",
      type: "string",
      default: "\"Done\"",
      description: "Button on the sent screen.",
    },
    {
      name: "stagger",
      type: "number",
      default: "11",
      description: "Frames between keypad taps as the amount is typed.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the send button and confirmation.",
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
      description: "Playback speed multiplier.",
    },
    {
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Gradients.sh preset id for the background shader.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the background shader parameters.",
    },
  ]}
/>