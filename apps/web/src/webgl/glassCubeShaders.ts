import * as THREE from 'three'

export interface GlassUniforms {
  [uniform: string]: THREE.IUniform
  uTexture: { value: THREE.Texture }
  uResolution: { value: THREE.Vector2 }
  uIorR: { value: number }
  uIorY: { value: number }
  uIorG: { value: number }
  uIorC: { value: number }
  uIorB: { value: number }
  uIorP: { value: number }
  uRefractPower: { value: number }
  uChromatic: { value: number }
  uSaturation: { value: number }
  uShininess: { value: number }
  uDiffuseness: { value: number }
  uFresnelPower: { value: number }
  uLight: { value: THREE.Vector3 }
  uBackside: { value: number }
}

export function createGlassUniforms(
  texture: THREE.Texture,
  resolution: THREE.Vector2,
  backside: boolean,
): GlassUniforms {
  return {
    uTexture: { value: texture },
    uResolution: { value: resolution },
    uIorR: { value: 1.15 },
    uIorY: { value: 1.16 },
    uIorG: { value: 1.18 },
    uIorC: { value: 1.22 },
    uIorB: { value: 1.22 },
    uIorP: { value: 1.22 },
    uRefractPower: { value: backside ? 0.22 : 0.3 },
    uChromatic: { value: 0.5 },
    uSaturation: { value: 1.08 },
    uShininess: { value: 90 },
    uDiffuseness: { value: 0.02 },
    uFresnelPower: { value: 5 },
    uLight: { value: new THREE.Vector3(-1, 1, 1) },
    uBackside: { value: backside ? 1 : 0 },
  }
}

export const glassVertexShader = /* glsl */ `
varying vec3 vNormal;
varying vec3 vEye;

void main() {
  vec4 worldPos = modelMatrix * vec4(position, 1.0);
  vec4 mvPos = viewMatrix * worldPos;
  gl_Position = projectionMatrix * mvPos;
  vNormal = normalize(normalMatrix * normal);
  vEye = normalize(mvPos.xyz);
}
`

export const glassFragmentShader = /* glsl */ `
uniform sampler2D uTexture;
uniform vec2 uResolution;
uniform float uIorR;
uniform float uIorY;
uniform float uIorG;
uniform float uIorC;
uniform float uIorB;
uniform float uIorP;
uniform float uRefractPower;
uniform float uChromatic;
uniform float uSaturation;
uniform float uShininess;
uniform float uDiffuseness;
uniform float uFresnelPower;
uniform vec3 uLight;
uniform float uBackside;

varying vec3 vNormal;
varying vec3 vEye;

const float LOOP = 16.0;

float specular(vec3 normal, vec3 light, vec3 view, float shininess, float diffuseness) {
  vec3 halfVec = normalize(light + view);
  return pow(max(dot(normal, halfVec), 0.0), shininess) + max(0.0, dot(normal, light)) * diffuseness;
}

void main() {
  vec2 uv = gl_FragCoord.xy / uResolution;
  vec3 normal = normalize(vNormal);
  if (uBackside > 0.5) normal = -normal;
  vec3 eye = normalize(vEye);

  vec3 color = vec3(0.0);

  for (float i = 0.0; i < LOOP; i++) {
    float slide = i / LOOP * 0.045;
    vec3 refrR = refract(eye, normal, 1.0 / uIorR);
    vec3 refrY = refract(eye, normal, 1.0 / uIorY);
    vec3 refrG = refract(eye, normal, 1.0 / uIorG);
    vec3 refrC = refract(eye, normal, 1.0 / uIorC);
    vec3 refrB = refract(eye, normal, 1.0 / uIorB);
    vec3 refrP = refract(eye, normal, 1.0 / uIorP);

    vec3 sR = texture2D(uTexture, uv + refrR.xy * (uRefractPower + slide * 1.0) * uChromatic).rgb;
    vec3 sY = texture2D(uTexture, uv + refrY.xy * (uRefractPower + slide * 1.0) * uChromatic).rgb;
    vec3 sG = texture2D(uTexture, uv + refrG.xy * (uRefractPower + slide * 2.0) * uChromatic).rgb;
    vec3 sC = texture2D(uTexture, uv + refrC.xy * (uRefractPower + slide * 2.5) * uChromatic).rgb;
    vec3 sB = texture2D(uTexture, uv + refrB.xy * (uRefractPower + slide * 3.0) * uChromatic).rgb;
    vec3 sP = texture2D(uTexture, uv + refrP.xy * (uRefractPower + slide * 1.0) * uChromatic).rgb;

    float r = sR.x * 0.5;
    float y = (sY.x * 2.0 + sY.y * 2.0 - sY.z) / 6.0;
    float g = sG.y * 0.5;
    float c = (sC.y * 2.0 + sC.z * 2.0 - sC.x) / 6.0;
    float b = sB.z * 0.5;
    float p = (sP.z * 2.0 + sP.x * 2.0 - sP.y) / 6.0;

    float R = r + (2.0 * p + 2.0 * y - c) / 3.0;
    float G = g + (2.0 * y + 2.0 * c - p) / 3.0;
    float B = b + (2.0 * c + 2.0 * p - y) / 3.0;

    color += vec3(R, G, B);
  }

  color /= LOOP;

  float luma = dot(color, vec3(0.2125, 0.7154, 0.0721));
  color = mix(vec3(luma), color, uSaturation);

  vec3 light = normalize(-uLight);
  vec3 view = -eye;
  float spec = specular(normal, light, view, uShininess, uDiffuseness)
    + 0.6 * specular(normal, vec3(1.0, 1.0, -1.0), view, uShininess * 0.6, uDiffuseness * 0.5);
  color += spec * (uBackside > 0.5 ? 0.35 : 1.0);

  float fresnel = pow(1.0 + dot(eye, normal), uFresnelPower);
  color = mix(color, vec3(1.0), fresnel * (uBackside > 0.5 ? 0.12 : 0.3));

  color += vec3(0.004, 0.005, 0.007);
  gl_FragColor = vec4(color, 1.0);
  #include <colorspace_fragment>
}
`

export const backgroundVertexShader = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = vec4(position.xy, 0.0, 1.0);
}
`

export const backgroundFragmentShader = /* glsl */ `
uniform sampler2D uTex;
varying vec2 vUv;
void main() {
  gl_FragColor = texture2D(uTex, vUv);
}
`
