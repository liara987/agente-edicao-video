import {Easing, interpolate} from 'remotion';

export const themes = {
  midnight: {bg:'#101322', ink:'#F7F5FC', quiet:'#BBBBD6', line:'#414865', plate:'#1D2742', accent:'#B7A8FE', active:'#73E5FF', alert:'#FFAF84'},
  paper: {bg:'#F6F1E7', ink:'#192D30', quiet:'#465F60', line:'#AEC3BA', plate:'#FEFBEF', accent:'#6045A3', active:'#126858', alert:'#9F3826'},
  blueprint: {bg:'#102B41', ink:'#EFF9FF', quiet:'#BDD5E8', line:'#3D6177', plate:'#1B3C54', accent:'#FBC985', active:'#8CE9E5', alert:'#FFC4A9'},
  oxide: {bg:'#281A19', ink:'#FFF1DC', quiet:'#DFC0AC', line:'#73564C', plate:'#472E29', accent:'#F6AD77', active:'#FCE5A3', alert:'#FC946A'},
} as const;
export type Theme = typeof themes[keyof typeof themes];
export type ThemeName = keyof typeof themes;

export const type = {display:48, lead:36, label:28, detail:24, mono:'Consolas, DejaVu Sans Mono, monospace', sans:'Bahnschrift, Segoe UI, DejaVu Sans, sans-serif'};
export const spacing = {tight:12, base:24, section:48};
export const surfaces = {radius:16, stroke:2, depth:12, shadow:'drop-shadow(0 13px 18px #0004)'};
export const safe = {portrait:{top:.12,right:.16,bottom:.25,left:.08}, landscape:{top:.08,right:.07,bottom:.14,left:.07}};
export const camera = {locked:1, inspect:1.04, detail:1.08};
export const light = {key:{x:.24,y:.18}, rimOpacity:.2};
export const beats = {response:.22, travel:.64, settle:.32, reading:1.2};
export const easing = {settle:Easing.bezier(.2,.75,.24,1), continuous:Easing.inOut(Easing.cubic), linear:Easing.linear};
export const transition = (t:number, a:number, b:number, curve:keyof typeof easing='settle') =>
  interpolate(t,[a,b],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:easing[curve]});
export const mix = (a:number, b:number, p:number) => a+(b-a)*p;
