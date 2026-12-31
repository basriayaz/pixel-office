// What hangs on the back wall, theme by theme (pieces/), and the measures of the wall.
import { walls as football } from "./pieces/football.js";
import { walls as fashion } from "./pieces/fashion.js";
import { walls as gothic } from "./pieces/gothic.js";
import { walls as music } from "./pieces/music.js";
import { walls as travel } from "./pieces/travel.js";
import { walls as dream } from "./pieces/dream.js";
import { walls as cheese } from "./pieces/cheese.js";
import { walls as classic } from "./pieces/default.js";
export { WALL_H, WINDOWS, WIN_Y } from "./wall.js";
export { clock } from "./pieces/props.js";
export const WALL3 = { ...classic, ...football, ...fashion, ...gothic, ...music, ...travel, ...dream, ...cheese };
