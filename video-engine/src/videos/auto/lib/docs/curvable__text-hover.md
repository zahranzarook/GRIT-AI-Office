Import: import { TextHover, TextHoverDefaults } from '<lib>/curvable/components/text-hover';
Spread TextHoverDefaults and override what you need.

Props:
text: string;
  variant: TextHoverVariant;
  lightMode: boolean;
  colorCount: number; // 1..5; only the first N colors are used in the gradient
  color1: string;
  color2: string;
  color3: string;
  color4: string;
  color5: string;