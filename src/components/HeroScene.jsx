import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';

export default function HeroScene() {
  const mountRef = useRef(null);
  const [hasFallback, setFallback] = useState(false);

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount) return;

    let renderer, animId;
    let onMouseMove, onTouchMove, onScroll, onResize;

    try {
      const width = mount.clientWidth || window.innerWidth || 1200;
      const height = mount.clientHeight || window.innerHeight || 800;

      // ─── Renderer ───────────────────────────────────────────────────────────
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'default' });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.setSize(width, height);
      renderer.setClearColor(0xf5f6f2, 1);
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.1;
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      mount.appendChild(renderer.domElement);

    // ─── Scene & Camera ─────────────────────────────────────────────────────
    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0xf5f6f2, 0.035);

    const camera = new THREE.PerspectiveCamera(
      45,
      mount.clientWidth / mount.clientHeight,
      0.1,
      100
    );
    camera.position.set(0, 0.2, 7.5);

    // ─── Root Group for Parallax ─────────────────────────────────────────────
    const rootGroup = new THREE.Group();
    scene.add(rootGroup);

    // ─── Professional Scientific Laboratory Lighting ────────────────────────
    const ambientLight = new THREE.AmbientLight(0xffffff, 1.8);
    scene.add(ambientLight);

    // Main studio key light
    const keyLight = new THREE.DirectionalLight(0xffffff, 2.2);
    keyLight.position.set(6, 8, 6);
    scene.add(keyLight);

    // Soft emerald accent light
    const emeraldLight = new THREE.PointLight(0x167d63, 3.2, 14, 1.4);
    emeraldLight.position.set(0.5, 2.5, 3.0);
    scene.add(emeraldLight);

    // Secondary scientific blue rim light
    const blueLight = new THREE.PointLight(0x4779b8, 3.8, 16, 1.2);
    blueLight.position.set(4.0, -1.5, -2.5);
    scene.add(blueLight);

    // Soft diffuse fill
    const fillLight = new THREE.DirectionalLight(0xeef1ec, 1.4);
    fillLight.position.set(3, 4, 2);
    scene.add(fillLight);

    // ─── Right-Side Focal Anchor Group ──────────────────────────────────────
    const focalGroup = new THREE.Group();
    focalGroup.position.set(1.65, -0.05, 0);
    rootGroup.add(focalGroup);

    // ─── 1. Large Transparent 3D Water Droplet (Lens Refraction) ────────────
    const dropletGroup = new THREE.Group();
    focalGroup.add(dropletGroup);

    const dropletGeo = new THREE.SphereGeometry(1.65, 64, 64);
    const posAttr = dropletGeo.attributes.position;
    for (let i = 0; i < posAttr.count; i++) {
      const y = posAttr.getY(i);
      if (y < 0) {
        posAttr.setY(i, y * 0.88);
      } else {
        posAttr.setY(i, y * 1.06);
      }
    }
    dropletGeo.computeVertexNormals();

    const dropletMat = new THREE.MeshPhysicalMaterial({
      color: 0xffffff,
      transmission: 0.95,
      ior: 1.333,
      roughness: 0.03,
      metalness: 0.05,
      thickness: 1.4,
      attenuationColor: new THREE.Color(0x4779b8),
      attenuationDistance: 3.2,
      specularColor: new THREE.Color(0x167d63),
      specularIntensity: 0.9,
      opacity: 0.95,
      transparent: true,
      side: THREE.FrontSide,
    });

    const dropletMesh = new THREE.Mesh(dropletGeo, dropletMat);
    dropletGroup.add(dropletMesh);

    // ─── 2. Microplastic Specimens (Suspended in Droplet) ───────────────────
    const particleGroup = new THREE.Group();
    dropletGroup.add(particleGroup);

    const particles = [];
    const interactiveParticleMeshes = [];
    const rng = (min, max) => Math.random() * (max - min) + min;

    // A. Floating Synthetic Fibres
    const fibreColors = [0x167d63, 0x4779b8, 0x27845f, 0xd69a36, 0x18211f, 0x4779b8];
    for (let i = 0; i < 9; i++) {
      const len = rng(0.4, 0.95);
      const fibreGeo = new THREE.CapsuleGeometry(0.022, len, 6, 12);
      const col = fibreColors[i % fibreColors.length];
      const fibreMat = new THREE.MeshStandardMaterial({
        color: col,
        roughness: 0.3,
        metalness: 0.15,
      });
      const fibreMesh = new THREE.Mesh(fibreGeo, fibreMat);

      const r = rng(0.2, 1.25);
      const theta = rng(0, Math.PI * 2);
      const phi = rng(0.3, Math.PI - 0.3);
      const initPos = new THREE.Vector3(
        r * Math.sin(phi) * Math.cos(theta),
        r * Math.cos(phi) * 0.85,
        r * Math.sin(phi) * Math.sin(theta) * 0.9
      );
      fibreMesh.position.copy(initPos);
      fibreMesh.rotation.set(rng(0, Math.PI), rng(0, Math.PI), rng(0, Math.PI));

      particleGroup.add(fibreMesh);
      interactiveParticleMeshes.push(fibreMesh);

      particles.push({
        mesh: fibreMesh,
        basePos: initPos.clone(),
        currentPos: initPos.clone(),
        velocity: new THREE.Vector3(),
        rotSpeed: new THREE.Vector3(rng(-0.004, 0.004), rng(-0.004, 0.004), rng(-0.002, 0.002)),
        type: 'fibre',
      });
    }

    // B. Irregular Plastic Fragments
    const fragColors = [0x167d63, 0x4779b8, 0xd69a36, 0x18211f, 0x27845f];
    for (let i = 0; i < 8; i++) {
      const rad = rng(0.07, 0.15);
      const fragGeo = new THREE.IcosahedronGeometry(rad, 0);
      const col = fragColors[i % fragColors.length];
      const fragMat = new THREE.MeshStandardMaterial({
        color: col,
        roughness: 0.35,
        metalness: 0.2,
        transparent: true,
        opacity: rng(0.85, 0.95),
      });
      const fragMesh = new THREE.Mesh(fragGeo, fragMat);

      const r = rng(0.25, 1.35);
      const theta = rng(0, Math.PI * 2);
      const phi = rng(0.2, Math.PI - 0.2);
      const initPos = new THREE.Vector3(
        r * Math.sin(phi) * Math.cos(theta),
        r * Math.cos(phi) * 0.85,
        r * Math.sin(phi) * Math.sin(theta) * 0.9
      );
      fragMesh.position.copy(initPos);
      fragMesh.rotation.set(rng(0, Math.PI), rng(0, Math.PI), rng(0, Math.PI));

      particleGroup.add(fragMesh);
      interactiveParticleMeshes.push(fragMesh);

      particles.push({
        mesh: fragMesh,
        basePos: initPos.clone(),
        currentPos: initPos.clone(),
        velocity: new THREE.Vector3(),
        rotSpeed: new THREE.Vector3(rng(-0.003, 0.003), rng(-0.003, 0.003), rng(-0.003, 0.003)),
        type: 'fragment',
      });
    }

    // C. Thin Microplastic Films
    for (let i = 0; i < 5; i++) {
      const w = rng(0.25, 0.45);
      const h = rng(0.15, 0.35);
      const filmGeo = new THREE.PlaneGeometry(w, h);
      const filmMat = new THREE.MeshStandardMaterial({
        color: 0x167d63,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: rng(0.35, 0.6),
        roughness: 0.2,
        metalness: 0.1,
      });
      const filmMesh = new THREE.Mesh(filmGeo, filmMat);

      const r = rng(0.3, 1.2);
      const theta = rng(0, Math.PI * 2);
      const phi = rng(0.3, Math.PI - 0.3);
      const initPos = new THREE.Vector3(
        r * Math.sin(phi) * Math.cos(theta),
        r * Math.cos(phi) * 0.85,
        r * Math.sin(phi) * Math.sin(theta) * 0.85
      );
      filmMesh.position.copy(initPos);
      filmMesh.rotation.set(rng(0, Math.PI), rng(0, Math.PI), rng(0, Math.PI));

      particleGroup.add(filmMesh);
      interactiveParticleMeshes.push(filmMesh);

      particles.push({
        mesh: filmMesh,
        basePos: initPos.clone(),
        currentPos: initPos.clone(),
        velocity: new THREE.Vector3(),
        rotSpeed: new THREE.Vector3(rng(-0.002, 0.002), rng(-0.002, 0.002), rng(-0.002, 0.002)),
        type: 'film',
      });
    }

    // D. Small Spherical Beads & Pellets
    const beadColors = [0x4779b8, 0x167d63, 0xd69a36, 0x18211f];
    for (let i = 0; i < 7; i++) {
      const br = rng(0.045, 0.095);
      const beadGeo = new THREE.SphereGeometry(br, 16, 16);
      const bCol = beadColors[i % beadColors.length];
      const beadMat = new THREE.MeshStandardMaterial({
        color: bCol,
        roughness: 0.25,
        metalness: 0.3,
      });
      const beadMesh = new THREE.Mesh(beadGeo, beadMat);

      const r = rng(0.2, 1.4);
      const theta = rng(0, Math.PI * 2);
      const phi = rng(0.2, Math.PI - 0.2);
      const initPos = new THREE.Vector3(
        r * Math.sin(phi) * Math.cos(theta),
        r * Math.cos(phi) * 0.85,
        r * Math.sin(phi) * Math.sin(theta) * 0.9
      );
      beadMesh.position.copy(initPos);

      particleGroup.add(beadMesh);
      interactiveParticleMeshes.push(beadMesh);

      particles.push({
        mesh: beadMesh,
        basePos: initPos.clone(),
        currentPos: initPos.clone(),
        velocity: new THREE.Vector3(),
        rotSpeed: new THREE.Vector3(0, 0, 0),
        type: 'bead',
      });
    }

    // ─── 3. Detailed Scientific Microscope Stand (Refined Lab Metal) ───────
    const microscopeGroup = new THREE.Group();
    microscopeGroup.position.set(0.65, -0.6, -1.8);
    microscopeGroup.scale.set(1.15, 1.15, 1.15);
    focalGroup.add(microscopeGroup);

    const darkMetal = new THREE.MeshStandardMaterial({
      color: 0x2A3533,
      roughness: 0.3,
      metalness: 0.85,
    });
    const titaniumMetal = new THREE.MeshStandardMaterial({
      color: 0x6E7B77,
      roughness: 0.25,
      metalness: 0.9,
    });
    const emeraldAccent = new THREE.MeshStandardMaterial({
      color: 0x167D63,
      roughness: 0.2,
      metalness: 0.2,
    });

    // Base
    const scopeBase = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.5, 0.25, 36), darkMetal);
    scopeBase.position.y = -1.5;
    microscopeGroup.add(scopeBase);

    // Upright arm
    const scopeArm = new THREE.Mesh(new THREE.BoxGeometry(0.45, 2.8, 0.6), darkMetal);
    scopeArm.position.set(-0.6, 0.2, -0.5);
    microscopeGroup.add(scopeArm);

    // Specimen Stage
    const scopeStage = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.12, 1.8), titaniumMetal);
    scopeStage.position.set(0, -0.35, 0.1);
    microscopeGroup.add(scopeStage);

    // Stage Slide Glass Holder
    const slideHolder = new THREE.Mesh(
      new THREE.BoxGeometry(1.4, 0.04, 0.6),
      new THREE.MeshPhysicalMaterial({ transmission: 0.92, opacity: 0.85, transparent: true, roughness: 0.05 })
    );
    slideHolder.position.set(0, -0.27, 0.1);
    microscopeGroup.add(slideHolder);

    // Turret
    const turret = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.55, 0.2, 24), titaniumMetal);
    turret.position.set(0, 0.7, 0.1);
    microscopeGroup.add(turret);

    // Objective barrels
    for (let i = 0; i < 3; i++) {
      const angle = (i * Math.PI * 2) / 3;
      const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.15, 0.5, 16), darkMetal);
      barrel.position.set(Math.sin(angle) * 0.28, 0.42, Math.cos(angle) * 0.28 + 0.1);
      barrel.rotation.z = -Math.sin(angle) * 0.25;
      barrel.rotation.x = Math.cos(angle) * 0.25;
      microscopeGroup.add(barrel);

      if (i === 0) {
        const ring = new THREE.Mesh(new THREE.TorusGeometry(0.135, 0.02, 12, 24), emeraldAccent);
        ring.position.set(Math.sin(angle) * 0.28, 0.22, Math.cos(angle) * 0.28 + 0.1);
        ring.rotation.x = Math.PI / 2;
        microscopeGroup.add(ring);
      }
    }

    // Trinocular Head
    const head = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.5, 0.8), darkMetal);
    head.position.set(-0.25, 1.4, 0.0);
    microscopeGroup.add(head);

    // Eyepieces
    const eyeL = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.11, 0.7, 16), titaniumMetal);
    eyeL.position.set(-0.45, 1.9, 0.35);
    eyeL.rotation.x = -0.55;
    eyeL.rotation.z = -0.15;
    microscopeGroup.add(eyeL);

    const eyeR = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.11, 0.7, 16), titaniumMetal);
    eyeR.position.set(-0.05, 1.9, 0.35);
    eyeR.rotation.x = -0.55;
    eyeR.rotation.z = 0.15;
    microscopeGroup.add(eyeR);

    // Digital Camera Port
    const cameraPort = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.18, 0.35, 20), titaniumMetal);
    cameraPort.position.set(-0.25, 1.8, 0.0);
    microscopeGroup.add(cameraPort);

    const cameraSensor = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.4, 0.5), darkMetal);
    cameraSensor.position.set(-0.25, 2.15, 0.0);
    microscopeGroup.add(cameraSensor);

    const sensorLed = new THREE.Mesh(new THREE.SphereGeometry(0.04, 12, 12), emeraldAccent);
    sensorLed.position.set(-0.05, 2.25, 0.26);
    cameraSensor.add(sensorLed);

    // ─── 4. Ambient Depth Particles (Soft Focus) ───────────────────────────
    const ambientCount = 90;
    const ambientGeo = new THREE.BufferGeometry();
    const ambientPositions = new Float32Array(ambientCount * 3);
    const ambientColors = new Float32Array(ambientCount * 3);

    const cEmerald = new THREE.Color(0x167d63);
    const cBlue = new THREE.Color(0x4779b8);
    const cMuted = new THREE.Color(0xa5ada8);

    for (let i = 0; i < ambientCount; i++) {
      const i3 = i * 3;
      ambientPositions[i3] = rng(-4.5, 4.5);
      ambientPositions[i3 + 1] = rng(-3.0, 3.0);
      ambientPositions[i3 + 2] = rng(-3.5, 2.5);

      const rVal = Math.random();
      const col = rVal > 0.6 ? cEmerald : rVal > 0.3 ? cBlue : cMuted;
      ambientColors[i3] = col.r;
      ambientColors[i3 + 1] = col.g;
      ambientColors[i3 + 2] = col.b;
    }
    ambientGeo.setAttribute('position', new THREE.BufferAttribute(ambientPositions, 3));
    ambientGeo.setAttribute('color', new THREE.BufferAttribute(ambientColors, 3));

    const ambientMat = new THREE.PointsMaterial({
      size: 0.04,
      vertexColors: true,
      transparent: true,
      opacity: 0.5,
    });
    const ambientPoints = new THREE.Points(ambientGeo, ambientMat);
    rootGroup.add(ambientPoints);

    // ─── 5. Mouse Parallax & Interactions ──────────────────────────────────
    const mouse = { x: 0, y: 0, targetX: 0, targetY: 0 };
    const raycaster = new THREE.Raycaster();
    const mouseVec2 = new THREE.Vector2(-999, -999);

    const onMouseMove = (e) => {
      const nx = (e.clientX / window.innerWidth) * 2 - 1;
      const ny = -(e.clientY / window.innerHeight) * 2 + 1;
      mouse.targetX = nx;
      mouse.targetY = ny;
      mouseVec2.set(nx, ny);
    };
    window.addEventListener('mousemove', onMouseMove, { passive: true });

    const onTouchMove = (e) => {
      if (e.touches && e.touches[0]) {
        const nx = (e.touches[0].clientX / window.innerWidth) * 2 - 1;
        const ny = -(e.touches[0].clientY / window.innerHeight) * 2 + 1;
        mouse.targetX = nx;
        mouse.targetY = ny;
      }
    };
    window.addEventListener('touchmove', onTouchMove, { passive: true });

    let scrollProgress = 0;
    const onScroll = () => {
      const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
      scrollProgress = Math.min(1, Math.max(0, window.scrollY / (maxScroll || 1)));
    };
    window.addEventListener('scroll', onScroll, { passive: true });

    const onResize = () => {
      if (!mount) return;
      const w = mount.clientWidth;
      const h = mount.clientHeight;
      camera.aspect = w / h;

      if (w < 768) {
        focalGroup.position.set(0, -0.6, -1.0);
        camera.position.z = 8.5;
      } else {
        focalGroup.position.set(1.65, -0.05, 0);
        camera.position.z = 7.5;
      }

      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener('resize', onResize);
    onResize();

    // ─── 6. Animation Loop ──────────────────────────────────────────────────
    let animId;
    const clock = new THREE.Clock();

    const animate = () => {
      animId = requestAnimationFrame(animate);
      const elapsedTime = clock.getElapsedTime();

      mouse.x += (mouse.targetX - mouse.x) * 0.05;
      mouse.y += (mouse.targetY - mouse.y) * 0.05;

      camera.position.x = mouse.x * 0.45;
      camera.position.y = 0.2 + mouse.y * 0.35;
      camera.position.z = (mount.clientWidth < 768 ? 8.5 : 7.5) + scrollProgress * 2.2;
      camera.lookAt(focalGroup.position.x * 0.5, focalGroup.position.y * 0.5, 0);

      dropletGroup.rotation.y = elapsedTime * 0.18 + mouse.x * 0.65;
      dropletGroup.rotation.x = mouse.y * 0.35;

      const breathe = Math.sin(elapsedTime * 2.5) * 0.012;
      dropletMesh.scale.set(1 + breathe, 1 - breathe * 0.8, 1 + breathe);

      microscopeGroup.position.x = 0.65 - mouse.x * 0.25;
      microscopeGroup.position.y = -0.6 + mouse.y * 0.15;
      microscopeGroup.rotation.y = -0.15 + mouse.x * 0.2;

      const mouseWorldX = focalGroup.position.x + mouse.x * 2.0;
      const mouseWorldY = focalGroup.position.y + mouse.y * 2.0;

      particles.forEach((p) => {
        p.mesh.rotation.x += p.rotSpeed.x;
        p.mesh.rotation.y += p.rotSpeed.y;
        p.mesh.rotation.z += p.rotSpeed.z;

        p.basePos.x += Math.sin(elapsedTime * 0.8 + p.basePos.y) * 0.0006;
        p.basePos.y += Math.cos(elapsedTime * 0.8 + p.basePos.x) * 0.0006;

        const dx = p.mesh.position.x + focalGroup.position.x - mouseWorldX;
        const dy = p.mesh.position.y + focalGroup.position.y - mouseWorldY;
        const distSq = dx * dx + dy * dy;

        if (distSq < 1.8 && distSq > 0.001) {
          const dist = Math.sqrt(distSq);
          const force = (1.8 - dist) * 0.012;
          p.velocity.x += (dx / dist) * force;
          p.velocity.y += (dy / dist) * force;
        }

        const springX = (p.basePos.x - p.currentPos.x) * 0.035;
        const springY = (p.basePos.y - p.currentPos.y) * 0.035;
        p.velocity.x += springX;
        p.velocity.y += springY;
        p.velocity.multiplyScalar(0.92);
        p.currentPos.add(p.velocity);
        p.mesh.position.copy(p.currentPos);
      });

      const positions = ambientGeo.attributes.position.array;
      for (let i = 0; i < ambientCount; i++) {
        const i3 = i * 3 + 1;
        positions[i3] += Math.sin(elapsedTime + i) * 0.0012;
      }
      ambientGeo.attributes.position.needsUpdate = true;

      renderer.render(scene, camera);
    };

    animate();
    } catch (err) {
      console.warn('HeroScene: WebGL initialization failed or unsupported, rendering scientific fallback.', err);
      setFallback(true);
    }

    return () => {
      if (animId) cancelAnimationFrame(animId);
      if (onMouseMove) window.removeEventListener('mousemove', onMouseMove);
      if (onTouchMove) window.removeEventListener('touchmove', onTouchMove);
      if (onScroll) window.removeEventListener('scroll', onScroll);
      if (onResize) window.removeEventListener('resize', onResize);
      if (renderer) {
        try {
          renderer.dispose();
          if (renderer.domElement && mount && mount.contains(renderer.domElement)) {
            mount.removeChild(renderer.domElement);
          }
        } catch (e) {
          /* ignore dispose errors */
        }
      }
    };
  }, []);

  if (hasFallback) {
    return (
      <div
        style={{
          position: 'absolute',
          inset: 0,
          zIndex: 0,
          background: 'radial-gradient(ellipse at 70% 40%, rgba(22, 125, 99, 0.08) 0%, rgba(71, 121, 184, 0.05) 45%, #F5F6F2 75%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          overflow: 'hidden',
        }}
      >
        <svg width="100%" height="100%" style={{ opacity: 0.15, position: 'absolute', inset: 0 }}>
          <defs>
            <pattern id="scientific-grid" width="40" height="40" patternUnits="userSpaceOnUse">
              <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#167D63" strokeWidth="0.5" />
              <circle cx="0" cy="0" r="1.5" fill="#167D63" />
            </pattern>
          </defs>
          <rect width="100%" height="100%" fill="url(#scientific-grid)" />
        </svg>
      </div>
    );
  }

  return (
    <div
      ref={mountRef}
      style={{
        position: 'absolute',
        inset: 0,
        zIndex: 0,
        pointerEvents: 'auto',
      }}
    />
  );
}
