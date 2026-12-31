// The furniture of the classic office, piece by piece, and the parts every theme shares (web/office3d/pieces/).
import { kitchen } from "./pieces/kitchen.js";
import { work } from "./pieces/work.js";
import { lounge } from "./pieces/lounge.js";
export * from "./pieces/props.js";
export { desk, chair, SCREEN } from "./pieces/work.js";
export const PIECES = { ...kitchen, ...work, ...lounge };
