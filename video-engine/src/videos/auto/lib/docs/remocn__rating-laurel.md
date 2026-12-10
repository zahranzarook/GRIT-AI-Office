## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RatingLaurel } from "../lib/remocn/remocn/rating-laurel";

const RatingLaurelScene = () => (
  <RatingLaurel
    rating={4.9}
    title="Loved by builders"
    subtitle="Rated in the **top 5%** of launch tools"
    reviewCount={298}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="RatingLaurel"
    component={RatingLaurelScene}
    durationInFrames={540}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A laurel draws around a rolling `rating` number with a `title` and a subtitle (wrap words in `**` for emphasis). Category score chips appear, review cards fade up and glide sideways, and a "Show all reviews" button closes the beat. Pass `reviews`, `categories` and `reviewCount`; `device` picks a web card or a phone frame (portrait always uses phone). Ships light and dark via `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "rating",
      type: "number",
      default: "4.96",
      description: "The headline rating, shown to two decimals.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Loved by builders\"",
      description: "Heading under the wreath.",
    },
    {
      name: "subtitle",
      type: "string",
      default: "\"remocn is in the **top 5%** of launch tools, based on ratings, reviews, and reliability\"",
      description: "Supporting line; wrap words in ** for bold.",
    },
    {
      name: "ctaLabel",
      type: "string",
      default: "\"Install\"",
      description: "Label of the install button.",
    },
    {
      name: "priceLabel",
      type: "string",
      default: "\"Free\"",
      description: "Price in the phone layout's bottom bar.",
    },
    {
      name: "reviews",
      type: "RatingReview[]",
      default: "DEFAULT_REVIEWS",
      description: "Review cards: quote, name, city, optional date and hue.",
    },
    {
      name: "reviewCount",
      type: "number",
      default: "298",
      description: "Review count shown in the \"Show all reviews\" button.",
    },
    {
      name: "categories",
      type: "RatingCategory[]",
      default: "DEFAULT_CATEGORIES",
      description: "Category scores, each with label, score and icon.",
    },
    {
      name: "device",
      type: "\"web\" | \"phone\"",
      default: "\"web\"",
      description: "Show the layout as a web card or a phone frame.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the call-to-action button.",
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
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Color scheme. Ships light and dark.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "gradients.sh preset id for the animated ground.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the ground shader parameters.",
    },
  ]}
/>