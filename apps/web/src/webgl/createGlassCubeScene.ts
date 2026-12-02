import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { mergeVertices, mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import {
  backgroundFragmentShader,
  backgroundVertexShader,
  createGlassUniforms,
  glassFragmentShader,
  glassVertexShader,
} from './glassCubeShaders'

const MODEL_URL = 'https://motionsites.org/assets/prompt-media/fa96096e78c8153a70d2.glb'
const FOV = 30
const CAMERA_Z = 10

export interface GlassCubeScene {
  setVisible: (visible: boolean) => void
  dispose: () => void
}

function drawHeadline(canvas: HTMLCanvasElement, width: number, height: number, dpr: number): void {
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  canvas.width = Math.round(width * dpr)
  canvas.height = Math.round(height * dpr)

  ctx.fillStyle = '#0a0908'
  ctx.fillRect(0, 0, canvas.width, canvas.height)

  const mobile = width < 768 || width / height < 1
  const fs = Math.min(height * 0.16, width * (mobile ? 0.16 : 0.085))
  const lines = ['从记录', '到成长']
  ctx.font = `800 ${fs}px "PingFang SC", "Microsoft YaHei", sans-serif`
  const widest = Math.max(...lines.map((line) => ctx.measureText(line).width))
  const limit = width * (mobile ? 0.72 : 0.4)
  const fitted = widest > limit ? fs * (limit / widest) : fs

  ctx.fillStyle = '#f3efe7'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'alphabetic'
  ctx.font = `800 ${fitted}px "PingFang SC", "Microsoft YaHei", sans-serif`

  const cx = width * (mobile ? 0.5 : 0.505)
  const cy = height * (mobile ? 0.45 : 0.468)
  const gap = fitted * 1.07
  const cap = fitted * 0.7

  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  lines.forEach((line, index) => {
    ctx.fillText(line, cx, cy + cap / 2 + (index - (lines.length - 1) / 2) * gap)
  })
  ctx.setTransform(1, 0, 0, 1, 0, 0)
}

export function createGlassCubeScene(
  canvas: HTMLCanvasElement,
  options: { onReady?: () => void } = {},
): GlassCubeScene {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false })
  renderer.setClearColor(0x141210, 1)
  renderer.outputColorSpace = THREE.SRGBColorSpace
  const dpr = Math.min(window.devicePixelRatio || 1, 2)
  renderer.setPixelRatio(dpr)

  const scene = new THREE.Scene()
  const camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 100)
  camera.position.set(0, 0, CAMERA_Z)
  camera.lookAt(0, 0, 0)

  let width = 1
  let height = 1
  let bufferWidth = 1
  let bufferHeight = 1

  const headlineCanvas = document.createElement('canvas')
  const headlineTexture = new THREE.CanvasTexture(headlineCanvas)
  headlineTexture.colorSpace = THREE.NoColorSpace
  headlineTexture.minFilter = THREE.LinearFilter
  headlineTexture.magFilter = THREE.LinearFilter
  headlineTexture.generateMipmaps = false

  const resolution = new THREE.Vector2(1, 1)
  const bgScene = new THREE.Scene()
  const bgCamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
  const bgQuad = new THREE.Mesh(
    new THREE.PlaneGeometry(2, 2),
    new THREE.ShaderMaterial({
      uniforms: { uTex: { value: headlineTexture } },
      vertexShader: backgroundVertexShader,
      fragmentShader: backgroundFragmentShader,
      depthTest: false,
      depthWrite: false,
    }),
  )
  bgQuad.frustumCulled = false
  bgScene.add(bgQuad)

  const rtType = THREE.HalfFloatType
  let rtBack = new THREE.WebGLRenderTarget(1, 1, { type: rtType, colorSpace: THREE.SRGBColorSpace })
  let rtFront = new THREE.WebGLRenderTarget(1, 1, { type: rtType, colorSpace: THREE.SRGBColorSpace })

  const frontUniforms = createGlassUniforms(rtFront.texture, resolution, false)
  const backUniforms = createGlassUniforms(rtBack.texture, resolution, true)
  const frontMat = new THREE.ShaderMaterial({
    uniforms: frontUniforms,
    vertexShader: glassVertexShader,
    fragmentShader: glassFragmentShader,
    side: THREE.FrontSide,
  })
  const backMat = new THREE.ShaderMaterial({
    uniforms: backUniforms,
    vertexShader: glassVertexShader,
    fragmentShader: glassFragmentShader,
    side: THREE.BackSide,
  })

  const pivot = new THREE.Group()
  const spinner = new THREE.Group()
  pivot.add(spinner)
  scene.add(pivot)
  spinner.rotation.set(-0.5, 0.78, 0.24)

  let cubeMesh: THREE.Mesh | null = null
  let disposed = false
  let visible = true
  let raf = 0
  let lastTime = performance.now()
  let idleBlend = 0
  let velocityX = 0
  let velocityY = 0
  let dragging = false
  let lastPointer = { x: 0, y: 0 }
  let spinRemaining = 0

  function applyCube(geometry: THREE.BufferGeometry): void {
    if (disposed) return
    geometry.computeBoundingBox()
    const box = geometry.boundingBox
    if (box) {
      const center = new THREE.Vector3()
      box.getCenter(center)
      geometry.translate(-center.x, -center.y, -center.z)
      const size = new THREE.Vector3()
      box.getSize(size)
      const largest = Math.max(size.x, size.y, size.z) || 1
      geometry.scale(1 / largest, 1 / largest, 1 / largest)
    }
    geometry.computeVertexNormals()
    if (cubeMesh) {
      cubeMesh.geometry.dispose()
      cubeMesh.geometry = geometry
    } else {
      cubeMesh = new THREE.Mesh(geometry, frontMat)
      spinner.add(cubeMesh)
    }
    options.onReady?.()
  }

  function loadCube(): void {
    const loader = new GLTFLoader()
    loader.load(
      MODEL_URL,
      (gltf) => {
        if (disposed) return
        const geometries: THREE.BufferGeometry[] = []
        gltf.scene.updateMatrixWorld(true)
        gltf.scene.traverse((child) => {
          if (!(child instanceof THREE.Mesh) || !child.geometry) return
          let geometry = child.geometry.clone()
          for (const name of ['uv', 'color', 'tangent']) geometry.deleteAttribute(name)
          geometry = mergeVertices(geometry, 1e-4)
          geometry.computeVertexNormals()
          geometry.applyMatrix4(child.matrixWorld)
          geometries.push(geometry)
        })
        if (!geometries.length) {
          applyCube(new RoundedBoxGeometry(1, 1, 1, 8, 0.12))
          return
        }
        const merged = geometries.length === 1 ? geometries[0] : mergeGeometries(geometries)
        applyCube(merged || new RoundedBoxGeometry(1, 1, 1, 8, 0.12))
        geometries.forEach((geometry, index) => {
          if (geometry !== merged) geometry.dispose()
          if (index >= 0 && merged && geometry === merged) return
        })
      },
      undefined,
      () => {
        applyCube(new RoundedBoxGeometry(1, 1, 1, 8, 0.12))
      },
    )
  }

  function layout(): void {
    const rect = canvas.getBoundingClientRect()
    width = Math.max(1, rect.width)
    height = Math.max(1, rect.height)
    bufferWidth = Math.round(width * dpr)
    bufferHeight = Math.round(height * dpr)

    renderer.setSize(width, height, false)
    camera.aspect = width / height
    camera.updateProjectionMatrix()

    rtBack.setSize(bufferWidth, bufferHeight)
    rtFront.setSize(bufferWidth, bufferHeight)
    resolution.set(bufferWidth, bufferHeight)

    drawHeadline(headlineCanvas, width, height, dpr)
    headlineTexture.needsUpdate = true

    const visH = 2 * Math.tan(THREE.MathUtils.degToRad(FOV) / 2) * CAMERA_Z
    const visW = visH * camera.aspect
    const sx = width < 768 || width / height < 1 ? 0.5 : 0.517
    const sy = width < 768 || width / height < 1 ? 0.45 : 0.488
    pivot.position.set((sx - 0.5) * visW, (0.5 - sy) * visH, 0)
    const mobile = width < 768 || width / height < 1
    const px = Math.min(height * 0.56, width * (mobile ? 0.62 : 0.5))
    pivot.scale.setScalar((px / height) * visH)
  }

  function render(): void {
    renderer.setRenderTarget(rtBack)
    renderer.clear()
    renderer.render(bgScene, bgCamera)

    renderer.setRenderTarget(rtFront)
    renderer.clear()
    renderer.render(bgScene, bgCamera)
    if (cubeMesh) {
      cubeMesh.material = backMat
      renderer.autoClear = false
      renderer.render(scene, camera)
      renderer.autoClear = true
    }

    renderer.setRenderTarget(null)
    renderer.clear()
    renderer.render(bgScene, bgCamera)
    if (cubeMesh) {
      cubeMesh.material = frontMat
      renderer.autoClear = false
      renderer.clearDepth()
      renderer.render(scene, camera)
      renderer.autoClear = true
    }
  }

  function tick(now: number): void {
    raf = requestAnimationFrame(tick)
    const dt = Math.min((now - lastTime) / 1000, 0.05)
    lastTime = now
    const frames = dt * 60

    if (!dragging) {
      const qy = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), velocityY * frames)
      const qx = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), velocityX * frames)
      spinner.quaternion.premultiply(qy).premultiply(qx)
      const damp = Math.pow(0.94, frames)
      velocityX *= damp
      velocityY *= damp

      idleBlend = Math.min(1, idleBlend + dt)
      const idleY = 0.0035 * frames * idleBlend
      const idleX = 0.0012 * frames * idleBlend
      spinner.quaternion.premultiply(
        new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), idleY),
      )
      spinner.quaternion.premultiply(
        new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), idleX),
      )

      if (Math.abs(spinRemaining) > 0.0005) {
        const step = spinRemaining * Math.min(1, 0.09 * frames)
        spinner.quaternion.premultiply(
          new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), step),
        )
        spinRemaining -= step
      }
    }

    if (visible) render()
  }

  function onPointerDown(event: PointerEvent): void {
    dragging = true
    idleBlend = 0
    spinRemaining = 0
    velocityX = 0
    velocityY = 0
    lastPointer = { x: event.clientX, y: event.clientY }
    canvas.classList.add('dragging')
    canvas.setPointerCapture(event.pointerId)
  }

  function onPointerMove(event: PointerEvent): void {
    if (!dragging) return
    const dx = (event.clientX - lastPointer.x) * 0.008
    const dy = (event.clientY - lastPointer.y) * 0.008
    lastPointer = { x: event.clientX, y: event.clientY }
    velocityY = dx
    velocityX = dy
    const qy = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), dx)
    const qx = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), dy)
    spinner.quaternion.premultiply(qy).premultiply(qx)
  }

  function onPointerUp(event: PointerEvent): void {
    if (!dragging) return
    dragging = false
    idleBlend = 0
    canvas.classList.remove('dragging')
    if (canvas.hasPointerCapture(event.pointerId)) canvas.releasePointerCapture(event.pointerId)
  }

  function onResize(): void {
    layout()
  }

  function onFontsReady(): void {
    drawHeadline(headlineCanvas, width, height, dpr)
    headlineTexture.needsUpdate = true
  }

  canvas.addEventListener('pointerdown', onPointerDown)
  canvas.addEventListener('pointermove', onPointerMove)
  canvas.addEventListener('pointerup', onPointerUp)
  canvas.addEventListener('pointercancel', onPointerUp)
  window.addEventListener('resize', onResize)
  document.fonts?.addEventListener?.('loadingdone', onFontsReady)

  layout()
  loadCube()
  raf = requestAnimationFrame(tick)

  return {
    setVisible(next: boolean) {
      visible = next
    },
    dispose() {
      disposed = true
      cancelAnimationFrame(raf)
      canvas.removeEventListener('pointerdown', onPointerDown)
      canvas.removeEventListener('pointermove', onPointerMove)
      canvas.removeEventListener('pointerup', onPointerUp)
      canvas.removeEventListener('pointercancel', onPointerUp)
      window.removeEventListener('resize', onResize)
      document.fonts?.removeEventListener?.('loadingdone', onFontsReady)
      rtBack.dispose()
      rtFront.dispose()
      bgQuad.geometry.dispose()
      ;(bgQuad.material as THREE.Material).dispose()
      frontMat.dispose()
      backMat.dispose()
      if (cubeMesh) cubeMesh.geometry.dispose()
      headlineTexture.dispose()
      renderer.dispose()
    },
  }
}
