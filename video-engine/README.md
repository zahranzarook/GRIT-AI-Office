# Video engine (GRIT AI Office)

The office's video editor renders videos here with Remotion. The app writes the plan (`src/videos/auto/episode.json`)
and the voice timings, then renders the `AutoEpisode` composition. Packages download on the first video
(`npm install`). Remotion's licence: free for individuals and companies of up to 3 people; larger companies need a
Remotion company licence (https://www.remotion.dev/license).

Styles live in `src/videos/auto/styles/`. The page or brand name shown in a video comes from `episode.json`
(`brand`, `url`, `logo`); nothing is branded when they are empty.
