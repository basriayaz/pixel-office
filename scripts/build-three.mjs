// Bundles the parts of Three.js the 3D office uses into web/vendor/three.js, so the office works offline and `npx` installs stay small.
// Run after changing the list below or upgrading three: npm run build:three
import { build } from "esbuild";
import fs from "node:fs";
const { version } = JSON.parse(fs.readFileSync("node_modules/three/package.json", "utf8"));
await build({
  stdin: {
    contents: `
      export { WebGLRenderer, Scene, Group, Object3D, Mesh, SkinnedMesh, Skeleton, Bone, InstancedMesh, PerspectiveCamera, OrthographicCamera, Vector2, Vector3, Vector4, Quaternion, Euler,
        Matrix4, Color, Raycaster, Plane, Box3, Sphere, BufferGeometry, BufferAttribute, Float32BufferAttribute, CanvasTexture, PMREMGenerator, MeshStandardMaterial, MeshPhysicalMaterial, MeshBasicMaterial,
        ShaderMaterial, DirectionalLight, HemisphereLight, PointLight, SpotLight, AmbientLight, CylinderGeometry, SphereGeometry, LatheGeometry, TorusGeometry, PlaneGeometry, CircleGeometry, RingGeometry,
        WebGLRenderTarget, DepthTexture, HalfFloatType, UnsignedIntType, NoBlending, NoColorSpace, Texture, ShaderChunk, BoxGeometry, TubeGeometry, ConeGeometry, ExtrudeGeometry, ShapeGeometry, IcosahedronGeometry, CatmullRomCurve3, Shape, Path, DynamicDrawUsage,
        SRGBColorSpace, LinearSRGBColorSpace, ACESFilmicToneMapping, AgXToneMapping, NeutralToneMapping, NoToneMapping, PCFShadowMap, VSMShadowMap, RepeatWrapping, ClampToEdgeWrapping, LinearFilter, NearestFilter,
        LinearMipmapLinearFilter, DoubleSide, FrontSide, BackSide, ShadowMaterial, AdditiveBlending, MathUtils } from "three";
      export { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
      export { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
      export { mergeGeometries, mergeVertices } from "three/addons/utils/BufferGeometryUtils.js";`,
    resolveDir: process.cwd(), loader: "js",
  },
  bundle: true, minify: true, format: "esm", target: "es2022", legalComments: "none", outfile: "web/vendor/three.js",
  banner: { js: `/* three.js ${version} - MIT License - Copyright (c) 2010-2026 three.js authors - https://threejs.org (bundled by scripts/build-three.mjs) */` },
});
console.log("web/vendor/three.js", (fs.statSync("web/vendor/three.js").size / 1024).toFixed(0) + " KB, three " + version);
