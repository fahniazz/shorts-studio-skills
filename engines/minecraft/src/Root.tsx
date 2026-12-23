import React from "react";
import { Composition } from "remotion";
import { McPreview, McPreviewDefaults } from "./minecraft/McPreview";
import { McShort, McShortDefaults, mcShortMetadata } from "./minecraft/McShort";
import { LyricMc, LyricMcDefaults, lyricMcMetadata } from "./lyric/LyricMc";
import { DreamMc, DreamMcDefaults, dreamMcMetadata } from "./lyric/DreamMc";

// McPreview: one still of a staged set (npm run mc -- mc-preview <set>.voxel.json).
// McShort:   a whole short. base = the staged folder with plan.json + direction.json + voice.wav; its sets are the
//            sibling folders (public/mc-preview/<story>/<set>/world.json). Duration comes from plan.json.
// Add one <Composition> per story, like McDemo.
export const Root: React.FC = () => (
  <>
    <Composition id="McPreview" component={McPreview} durationInFrames={60} fps={30} width={1080} height={1920} defaultProps={{ ...McPreviewDefaults, dir: "mc-preview/demo/demo-yard", camera: "wide" }} />
    <Composition id="McDemo" component={McShort} durationInFrames={300} fps={30} width={1080} height={1920} defaultProps={{ ...McShortDefaults, base: "mc-preview/demo/short", tail: 0 }} calculateMetadata={mcShortMetadata} />
    <Composition id="DreamMc" component={DreamMc} durationInFrames={1200} fps={30} width={1080} height={1920} defaultProps={DreamMcDefaults} calculateMetadata={dreamMcMetadata} />
    <Composition id="LyricMc" component={LyricMc} durationInFrames={1200} fps={30} width={1080} height={1920} defaultProps={LyricMcDefaults} calculateMetadata={lyricMcMetadata} />
    <Composition id="McDemo10" component={McShort} durationInFrames={300} fps={30} width={1080} height={1920} defaultProps={{ ...McShortDefaults, base: "mc-preview/demo10/short", tail: 0 }} calculateMetadata={mcShortMetadata} />
  </>
);
