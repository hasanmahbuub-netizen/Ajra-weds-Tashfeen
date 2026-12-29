import React from 'react'; import { Composition } from 'remotion'; import { Routes, RoutesTall } from './Routes'; import { Slides } from './Slides'; import { Everybody } from './Everybody';
export const Root: React.FC = () => <>
  <Composition id="Routes" component={Routes} width={1600} height={1120} fps={24} durationInFrames={120} />
  <Composition id="Slides" component={Slides} width={1920} height={1080} fps={24} durationInFrames={432} />
  <Composition id="Everybody" component={Everybody} width={1620} height={1080} fps={24} durationInFrames={330} />
  <Composition id="EverybodyTall" component={Everybody} width={900} height={1950} fps={24} durationInFrames={330} />
  <Composition id="RoutesTall" component={RoutesTall} width={900} height={1950} fps={24} durationInFrames={120} />
</>;
