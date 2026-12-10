## Usage

```tsx
// src/Root.tsx
import { Composition, staticFile } from "remotion";
import { DeployPipeline } from "../lib/remocn/remocn/deploy-pipeline";

const DeployPipelineScene = () => <DeployPipeline project="orbit-web" domain="orbit.app" commitMessage="feat: ship dashboard" preview={staticFile("site.png")} />;

export const RemotionRoot = () => (
  <Composition
    id="DeployPipeline"
    component={DeployPipelineScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A deployment page opens with the project, commit and branch, then build logs stream line by line while a build timer counts up. When the last line lands the status flips to Ready and a site preview and Visit button appear. Pass `project`, `commitMessage`, `domain` and `logs`; the preview image defaults to a `staticFile("hero.png")` that only exists in the Remocn repo, so pass your own screenshot as `preview`. It has a `theme` prop and ships light and dark (dark by default).

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "project",
      type: "string",
      default: "\"remocn-web\"",
      description: "Project name shown in the deployment header.",
    },
    {
      name: "deploymentId",
      type: "string",
      default: "\"7Hq2xKfaW\"",
      description: "Deployment id shown in the summary.",
    },
    {
      name: "commitMessage",
      type: "string",
      default: "\"feat: launch video components\"",
      description: "Commit message shown under the deployment.",
    },
    {
      name: "commitSha",
      type: "string",
      default: "\"a4f9c21\"",
      description: "Short commit hash shown next to the branch.",
    },
    {
      name: "branch",
      type: "string",
      default: "\"main\"",
      description: "Git branch name.",
    },
    {
      name: "domain",
      type: "string",
      default: "\"remocn-web.kitebase.app\"",
      description: "Production domain shown in the summary and Visit link.",
    },
    {
      name: "environment",
      type: "string",
      default: "\"Production\"",
      description: "Environment shown in the summary (16:9 only).",
    },
    {
      name: "logsTitle",
      type: "string",
      default: "\"Build logs\"",
      description: "Heading above the log stream.",
    },
    {
      name: "visitLabel",
      type: "string",
      default: "\"Visit\"",
      description: "Button that appears once the deployment is ready.",
    },
    {
      name: "logs",
      type: "(string | DeployLogLine)[]",
      default: "DEFAULT_LOGS",
      description: "Build log lines; use `{ text, tone, wait }` to color or delay a line.",
    },
    {
      name: "buildSeconds",
      type: "number",
      default: "21",
      description: "Duration the counter lands on, in seconds.",
    },
    {
      name: "preview",
      type: "string",
      description: "Site screenshot shown once the deployment is ready.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for links and highlights.",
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
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the background shader parameters.",
    },
  ]}
/>