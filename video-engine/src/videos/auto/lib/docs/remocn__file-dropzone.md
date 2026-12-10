## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FileDropzone } from "../lib/remocn/remocn/file-dropzone";

const FileDropzoneScene = () => (
  <FileDropzone
    title="Upload files"
    destination="Research"
    files={[{ name: "Q3-board-deck.pdf", size: 4200000 }, { name: "customers.csv", size: 640000 }]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="FileDropzone"
    component={FileDropzoneScene}
    durationInFrames={390}
    fps={60}
    width={1280}
    height={720}
  />
);
```

An upload modal opens over an app window; file cards drop into the dropzone, rows appear with progress bars that finish at different times, then Upload is clicked and the files land in the table behind with a confirming toast. Pass `files` (name, size in bytes, optional type), `title` and `destination`. Pass `image` for the preview of image files; the default image only exists in the Remocn repo. Ships light and dark.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "files",
      type: "DropFile[]",
      default: "DEFAULT_FILES",
      description: "Up to three files: name, size in bytes, optional type",
    },
    {
      name: "title",
      type: "string",
      default: "\"Upload files\"",
      description: "Modal title",
    },
    {
      name: "destination",
      type: "string",
      default: "\"Research\"",
      description: "Where files go; shown in the window, rows and toast",
    },
    {
      name: "image",
      type: "string",
      default: "staticFile(\"reel/reel-2.jpg\")",
      description: "Preview for image files; default exists only in the Remocn repo",
    },
    {
      name: "prompt",
      type: "string",
      default: "\"Drop files here or\"",
      description: "Line in the empty drop zone, before the browse link.",
    },
    {
      name: "releaseLabel",
      type: "string",
      default: "\"Release to upload\"",
      description: "Line in the drop zone while files hover over it.",
    },
    {
      name: "hint",
      type: "string",
      default: "\"PDF, PNG or CSV, up to 50 MB\"",
      description: "Accepted types and size limit under the prompt.",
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
      default: "\"Geist\"",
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