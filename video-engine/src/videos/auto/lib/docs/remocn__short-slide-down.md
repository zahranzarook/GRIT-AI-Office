## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ShortSlideDown } from "../lib/remocn/remocn/short-slide-down";

const ShortSlideDownScene = () => (
  <ShortSlideDown text="Build from above." entryOffset={28} />
);

export const RemotionRoot = () => (
  <Composition
    id="ShortSlideDown"
    component={ShortSlideDownScene}
    durationInFrames={120}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each word drops in from above onto its own line and pushes the existing words down so the growing stack stays vertically centered — the words split onto separate lines, best for short three-word headings.

This is a layout-aware effect — it measures word heights to keep the stack centered, so it works best with short headings.

### With Backdrop

The component renders transparent — supply the background via `Backdrop`. It ships single-theme; edit the copied file to re-theme colors.

Pair with `Backdrop` to place the text inside a full-frame fill with a rounded, shadowed content frame:

```tsx
import { Composition } from "remotion";
import { ShortSlideDown } from "../lib/remocn/remocn/short-slide-down";
import { Backdrop } from "../lib/remocn/remocn/backdrop";

const ShortSlideDownScene = () => (
  <Backdrop fill={{ type: "color", value: "#ffffff" }}>
    <ShortSlideDown text="Build from above." entryOffset={28} />
  </Backdrop>
);

export const RemotionRoot = () => (
  <Composition
    id="ShortSlideDown"
    component={ShortSlideDownScene}
    durationInFrames={120}
    fps={60}
    width={1280}
    height={720}
  />
);
```

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      required: true,
      description: "The phrase to build. Each word becomes its own line; best with short three-word phrases.",
    },
    {
      name: "entryOffset",
      type: "number",
      default: "28",
      description: "How far in pixels each incoming word starts above its line before dropping in.",
    },
    {
      name: "fontSize",
      type: "number",
      default: "72",
      description: "Font size in pixels",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "600",
      description: "CSS font-weight",
    },
    {
      name: "color",
      type: "string",
      default: "\"#171717\"",
      description: "Text color (any valid CSS color)",
    },
    {
      name: "className",
      type: "string",
      description: "Optional className passed to the stack container",
    },
  ]}
/>