import React from 'react';
import {Composition,registerRoot,AbsoluteFill} from 'remotion';
import {Motion, SceneProps} from './scenes';
const defaults:SceneProps={width:1080,height:1920,fps:30,durationInFrames:150,kind:'websocket',title:'WebSocket',labels:['Cliente','Servidor'],mode:'fullscreen'};
const Root=()=> <Composition id="MotionScene" component={Motion} width={1080} height={1920} fps={30} durationInFrames={150} defaultProps={defaults} calculateMetadata={({props})=>({width:props.width,height:props.height,fps:props.fps,durationInFrames:props.durationInFrames})}/>;
registerRoot(Root);
