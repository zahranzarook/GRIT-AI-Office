Import: import { TwoDropsBg, TwoDropsBgDefaults } from '<lib>/curvable/components/two-drops-bg';
Spread TwoDropsBgDefaults and override what you need.

Props:
primary: string;
  opacity: number;
  lapPeriod: number;
  loops: number;
  infiniteLoop: boolean;
  // false = dark canvas (screen blend, additive glow); true = light canvas
  // (multiply blend, inverted role mapping so the drops read on white).
  lightMode: boolean;