Import: import { CurvableTypes, CurvableTypesDefaults } from '<lib>/curvable/components/curvable-types';
Spread CurvableTypesDefaults and override what you need.

Props:
primary: string;          // entry tint colour for every non-first word (when tintEntry on)
  text: string;
  perWordReveal: boolean;   // false = per-letter cascade; true = whole word at once
  tintEntry: boolean;       // false = words appear in resting text colour;
                            // true = words start in `primary` and fade to text colour
  lightMode: boolean;