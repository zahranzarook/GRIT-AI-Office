Import: import { BulbBg, BulbBgDefaults } from '<lib>/curvable/components/bulb-bg';
Spread BulbBgDefaults and override what you need.

Props:
primary: string;
  peakRise: number;
  infiniteLoop: boolean;
  loops: number;
  exitDirection: ExitDirection;
  // false = dark canvas + dark-bg palette; true = light canvas + light-bg
  // palette (deepGlow fades to near-white, shadow tints darker).
  lightMode: boolean;