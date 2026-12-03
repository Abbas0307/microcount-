import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';

export default function MicroscopeScene({ activeChannel = 'gfp', isDropletZoomed = false, onToggleDropletZoom }) {
  const mountRef = useRef(null);
  const [hoveredComponent, setHoveredComponent] = useState(null);
  const [hudCoord, setHudCoord] = useState({ x: 0, y: 0 });
  const [isInteracting, setIsInteracting] = useState(false);

  // References for cross-scope manipulation
  const sceneStateRef = useRef({
    camera: null,
    renderer: null,
    scene: null,
    microscopeGroup: null,
    dropletMesh: null,
    dropletMicrobes: [],
    particlesMesh: null,
    particlePositions: null,
    particleBasePositions: null,
    particleVelocities: null,
    interactiveMeshes: [],
    mouse: new THREE.Vector2(-10, -10),
    targetRotation: { x: 0.15, y: -0.4 },
    currentRotation: { x: 0.15, y: -0.4 },
    isDragging: false,
    dragStart: { x: 0, y: 0 },
    laserLight: null,
    targetCameraPos: new THREE.Vector3(0, 1.2, 5.2),
    targetLookAt: new THREE.Vector3(0, 0.4, 0),
    currentCameraPos: new THREE.Vector3(0, 1.2, 5.2),
    currentLookAt: new THREE.Vector3(0, 0.4, 0),
  });

  // Handle active laser channel shift
  useEffect(() => {
    const { laserLight } = sceneStateRef.current;
    if (!laserLight) return;
    if (activeChannel === 'gfp') {
      laserLight.color.setHex(0xCCFF00); // Acidic lime
    } else if (activeChannel === 'uv' || activeChannel === 'dapi') {
      laserLight.color.setHex(0x0047FF); // Cobalt blue
    } else {
      laserLight.color.setHex(0x00FFFF); // Cyan brightfield
    }
  }, [activeChannel]);

  // Handle droplet zoom toggle
  useEffect(() => {
    const state = sceneStateRef.current;
    if (isDropletZoomed) {
      // Zoom into the suspended water droplet on the stage
      state.targetCameraPos.set(0.65, 0.72, 1.45);
      state.targetLookAt.set(0.55, 0.65, 0);
    } else {
      // Full macroscopic scientific instrument view
      state.targetCameraPos.set(0.2, 1.2, 5.2);
      state.targetLookAt.set(0.1, 0.4, 0);
    }
  }, [isDropletZoomed]);

  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    const width = container.clientWidth;
    const height = container.clientHeight;

    // --- 1. SCENE SETUP ---
    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x070809, 0.09);

    const camera = new THREE.PerspectiveCamera(38, width / height, 0.1, 100);
    camera.position.set(0.2, 1.2, 5.2);

    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance',
    });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.2;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    container.appendChild(renderer.domElement);

    sceneStateRef.current.camera = camera;
    sceneStateRef.current.renderer = renderer;
    sceneStateRef.current.scene = scene;

    // --- 2. SCIENTIFIC LIGHTING RIG ---
    const ambientLight = new THREE.AmbientLight(0x1B2129, 1.5);
    scene.add(ambientLight);

    // Key directional light with cold technical tint
    const keyLight = new THREE.DirectionalLight(0xd9e5ff, 2.5);
    keyLight.position.set(4, 6, 5);
    scene.add(keyLight);

    // Rim light: acidic lime accent highlighting edges
    const rimLightLime = new THREE.DirectionalLight(0xCCFF00, 2.2);
    rimLightLime.position.set(-5, -2, -3);
    scene.add(rimLightLime);

    // Stage laser illuminator (substage excitation)
    const laserLight = new THREE.SpotLight(0xCCFF00, 6.0, 10, Math.PI / 6, 0.4, 1.2);
    laserLight.position.set(0.5, -0.4, 0);
    laserLight.target.position.set(0.5, 0.7, 0);
    scene.add(laserLight);
    scene.add(laserLight.target);
    sceneStateRef.current.laserLight = laserLight;

    // Secondary cobalt backlight
    const cobaltFill = new THREE.PointLight(0x0047FF, 3.5, 8);
    cobaltFill.position.set(-2, 3, 2);
    scene.add(cobaltFill);

    // --- 3. MATERIALS ---
    const matteDarkMetal = new THREE.MeshStandardMaterial({
      color: 0x14181F,
      roughness: 0.35,
      metalness: 0.85,
    });

    const brushedTitanium = new THREE.MeshStandardMaterial({
      color: 0x3A4452,
      roughness: 0.22,
      metalness: 0.95,
    });

    const chromeKnurl = new THREE.MeshStandardMaterial({
      color: 0xE2E8F0,
      roughness: 0.15,
      metalness: 0.98,
    });

    const limeAccentMat = new THREE.MeshStandardMaterial({
      color: 0xCCFF00,
      roughness: 0.2,
      metalness: 0.1,
      emissive: 0x446600,
      emissiveIntensity: 0.4,
    });

    const cobaltMat = new THREE.MeshStandardMaterial({
      color: 0x0047FF,
      roughness: 0.3,
      metalness: 0.4,
      emissive: 0x001A80,
      emissiveIntensity: 0.3,
    });

    const opticalGlassMat = new THREE.MeshPhysicalMaterial({
      color: 0x88CCFF,
      metalness: 0.1,
      roughness: 0.05,
      transmission: 0.92,
      ior: 1.52,
      transparent: true,
      opacity: 0.85,
    });

    // --- 4. PROCEDURAL HIGH-END SCIENTIFIC MICROSCOPE ---
    const microscopeGroup = new THREE.Group();
    scene.add(microscopeGroup);
    sceneStateRef.current.microscopeGroup = microscopeGroup;

    const interactiveMeshes = [];

    // [A] Massive Machined Base
    const baseBottomGeo = new THREE.CylinderGeometry(1.6, 1.8, 0.28, 36);
    const baseBottom = new THREE.Mesh(baseBottomGeo, matteDarkMetal);
    baseBottom.position.y = -1.2;
    microscopeGroup.add(baseBottom);

    const baseTopGeo = new THREE.BoxGeometry(1.9, 0.24, 2.2);
    const baseTop = new THREE.Mesh(baseTopGeo, matteDarkMetal);
    baseTop.position.set(0, -0.96, 0.1);
    microscopeGroup.add(baseTop);

    // Acidic lime base status line
    const baseAccentGeo = new THREE.BoxGeometry(1.92, 0.04, 0.02);
    const baseAccent = new THREE.Mesh(baseAccentGeo, limeAccentMat);
    baseAccent.position.set(0, -0.86, 1.21);
    microscopeGroup.add(baseAccent);

    // [B] Precision Knurled Adjustment Knobs (Coarse & Fine Focus)
    const coarseKnobGeo = new THREE.CylinderGeometry(0.36, 0.36, 0.3, 24);
    coarseKnobGeo.rotateZ(Math.PI / 2);
    const knobLeft = new THREE.Mesh(coarseKnobGeo, chromeKnurl);
    knobLeft.position.set(-1.08, -0.7, -0.1);
    microscopeGroup.add(knobLeft);

    const fineKnobGeo = new THREE.CylinderGeometry(0.22, 0.22, 0.42, 24);
    fineKnobGeo.rotateZ(Math.PI / 2);
    const fineKnobLeft = new THREE.Mesh(fineKnobGeo, brushedTitanium);
    fineKnobLeft.position.set(-1.18, -0.7, -0.1);
    microscopeGroup.add(fineKnobLeft);

    const knobRight = knobLeft.clone();
    knobRight.position.x = 1.08;
    microscopeGroup.add(knobRight);

    const fineKnobRight = fineKnobLeft.clone();
    fineKnobRight.position.x = 1.18;
    microscopeGroup.add(fineKnobRight);

    // [C] Curved Upright Arm (Pillar)
    const armPillarGeo = new THREE.BoxGeometry(0.55, 1.7, 0.7);
    const armPillar = new THREE.Mesh(armPillarGeo, matteDarkMetal);
    armPillar.position.set(0, -0.1, -0.7);
    microscopeGroup.add(armPillar);

    const armUpperGeo = new THREE.BoxGeometry(0.55, 0.45, 1.4);
    const armUpper = new THREE.Mesh(armUpperGeo, matteDarkMetal);
    armUpper.position.set(0, 0.95, -0.1);
    microscopeGroup.add(armUpper);

    // [D] Abbe Substage Condenser & Laser Collimator
    const condenserGroup = new THREE.Group();
    condenserGroup.position.set(0.5, -0.15, 0.2);

    const condenserBodyGeo = new THREE.CylinderGeometry(0.32, 0.42, 0.5, 24);
    const condenserBody = new THREE.Mesh(condenserBodyGeo, brushedTitanium);
    condenserGroup.add(condenserBody);

    const condenserLens = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.08, 24), opticalGlassMat);
    condenserLens.position.y = 0.26;
    condenserGroup.add(condenserLens);

    // Laser excitation ring
    const laserRing = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.025, 12, 32), limeAccentMat);
    laserRing.rotation.x = Math.PI / 2;
    laserRing.position.y = 0.1;
    condenserGroup.add(laserRing);

    condenserBody.userData = {
      name: 'SUBSTAGE CONDENSER & LASER COLLIMATOR',
      spec: 'λ 488nm / 532nm Dual Collimated Solid-State Engine',
      metric: 'Illumination NA: 1.25 Achromatic-Aplanatic',
    };
    interactiveMeshes.push(condenserBody);
    microscopeGroup.add(condenserGroup);

    // [E] Motorized Piezo Specimen Stage
    const stagePlateGeo = new THREE.BoxGeometry(1.6, 0.1, 1.4);
    const stagePlate = new THREE.Mesh(stagePlateGeo, brushedTitanium);
    stagePlate.position.set(0.5, 0.35, 0.2);

    // Slide clips & Vernier caliper details
    const caliperBar = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.03, 0.06), chromeKnurl);
    caliperBar.position.set(0, 0.07, -0.35);
    stagePlate.add(caliperBar);

    const glassSlide = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.02, 0.5), opticalGlassMat);
    glassSlide.position.set(0, 0.06, 0);
    stagePlate.add(glassSlide);

    stagePlate.userData = {
      name: 'MOTORIZED PIEZO STAGE',
      spec: 'XY Travel: 75×50mm | Step Precision: < 1.0 nm',
      metric: 'Closed-loop capacitive positioning feedback',
    };
    interactiveMeshes.push(stagePlate);
    microscopeGroup.add(stagePlate);

    // [F] Revolving Objective Turret (Nosepiece)
    const turretGeo = new THREE.CylinderGeometry(0.5, 0.6, 0.22, 24);
    const turret = new THREE.Mesh(turretGeo, chromeKnurl);
    turret.position.set(0.5, 1.1, 0.2);
    microscopeGroup.add(turret);

    // Objective Lenses (3 revolving barrels)
    const createObjective = (angle, colorHex, label, spec, isPrimary = false) => {
      const objGroup = new THREE.Group();
      objGroup.rotation.y = angle;

      const barrelGeo = new THREE.CylinderGeometry(0.14, 0.18, 0.48, 20);
      const barrel = new THREE.Mesh(barrelGeo, matteDarkMetal);
      barrel.position.set(0.24, -0.28, 0);
      barrel.rotation.z = -0.28;
      objGroup.add(barrel);

      // Accent ring
      const ringMat = new THREE.MeshStandardMaterial({
        color: colorHex,
        emissive: colorHex,
        emissiveIntensity: 0.35,
        roughness: 0.3,
        metalness: 0.7,
      });
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.165, 0.025, 12, 24), ringMat);
      ring.position.set(0.28, -0.42, 0);
      ring.rotation.x = Math.PI / 2;
      ring.rotation.y = -0.28;
      objGroup.add(ring);

      const lensTip = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, 0.1, 16), opticalGlassMat);
      lensTip.position.set(0.31, -0.52, 0);
      lensTip.rotation.z = -0.28;
      objGroup.add(lensTip);

      barrel.userData = {
        name: label,
        spec: spec,
        metric: isPrimary ? 'RESOLUTION: 0.18µm | NA: 1.40 OIL' : 'FIELD OF VIEW: 480µm',
      };
      interactiveMeshes.push(barrel);

      return objGroup;
    };

    const obj1 = createObjective(0, 0xCCFF00, 'PLAN-APOCHROMAT 100X / 1.40 OIL', 'Refractive Index Oil Immersion (n=1.518)', true);
    const obj2 = createObjective((2 * Math.PI) / 3, 0x0047FF, 'PLAN-FLUOTAR 40X / 0.85', 'Phase Contrast Epifluorescence', false);
    const obj3 = createObjective((4 * Math.PI) / 3, 0xE2E8F0, 'PLAN-ACHROMAT 10X / 0.30', 'Rapid Scout & Low-Mag Tiling', false);

    turret.add(obj1);
    turret.add(obj2);
    turret.add(obj3);

    // [G] Trinocular Head & Neural Sensor Array
    const headBlock = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.45, 0.8), matteDarkMetal);
    headBlock.position.set(0, 1.25, 0.2);
    microscopeGroup.add(headBlock);

    // Ocular tubes (eyepieces)
    const createEyepiece = (xOffset) => {
      const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.12, 0.65, 16), brushedTitanium);
      tube.position.set(xOffset, 1.6, 0.6);
      tube.rotation.x = -0.65;

      const eyeCup = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.12, 0.15, 16), matteDarkMetal);
      eyeCup.position.set(0, 0.34, 0);
      tube.add(eyeCup);
      return tube;
    };
    microscopeGroup.add(createEyepiece(-0.2));
    microscopeGroup.add(createEyepiece(0.2));

    // Neural Sensor Camera Port (Vertical digital C-mount)
    const cameraCmount = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.22, 0.3, 20), chromeKnurl);
    cameraCmount.position.set(0, 1.58, 0.15);
    microscopeGroup.add(cameraCmount);

    const neuralSensorBox = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.45, 0.55), matteDarkMetal);
    neuralSensorBox.position.set(0, 1.95, 0.15);

    // Cobalt status LED
    const statusLed = new THREE.Mesh(new THREE.SphereGeometry(0.04, 12, 12), cobaltMat);
    statusLed.position.set(0.22, 0.12, 0.28);
    neuralSensorBox.add(statusLed);

    neuralSensorBox.userData = {
      name: 'EDGE NEURAL SENSOR UNIT',
      spec: 'Sony Pregius S Back-Illuminated CMOS (24.5 MP)',
      metric: 'Tensor Ingestion: 50,000 cells/sec @ 120 FPS',
    };
    interactiveMeshes.push(neuralSensorBox);
    microscopeGroup.add(neuralSensorBox);

    // --- 5. TRANSPARENT WATER DROPLET WITH SUSPENDED MICRO-ORGANISMS ---
    // Physical Water Droplet with authentic index of refraction
    const dropletGeo = new THREE.SphereGeometry(0.38, 48, 48);
    // Deform geometry slightly to create natural surface tension teardrop/flattened shape
    const posAttr = dropletGeo.attributes.position;
    for (let i = 0; i < posAttr.count; i++) {
      let y = posAttr.getY(i);
      let x = posAttr.getX(i);
      let z = posAttr.getZ(i);
      // Flat bottom against the glass slide, slight dome bulge on top
      if (y < 0) {
        posAttr.setY(i, y * 0.72);
      } else {
        posAttr.setY(i, y * 1.15);
      }
    }
    dropletGeo.computeVertexNormals();

    const waterDropletMat = new THREE.MeshPhysicalMaterial({
      color: 0xE8F4FF,
      roughness: 0.04,
      metalness: 0.05,
      transmission: 0.96,
      ior: 1.333, // Real water IOR
      thickness: 1.1,
      specularIntensity: 1.0,
      specularColor: 0xCCFF00,
      attenuationColor: 0x0047FF,
      attenuationDistance: 2.2,
      transparent: true,
      opacity: 0.9,
    });

    const dropletMesh = new THREE.Mesh(dropletGeo, waterDropletMat);
    // Placed right on the specimen stage in the optical focal axis
    dropletMesh.position.set(0.5, 0.65, 0.2);
    microscopeGroup.add(dropletMesh);
    sceneStateRef.current.dropletMesh = dropletMesh;

    dropletMesh.userData = {
      name: 'MICROFLUIDIC DROPLET SAMPLE',
      spec: 'Suspension: 50µL Aqueous Medium (pH 7.35)',
      metric: 'Contains: Pseudomonas aeruginosa & Polystyrene Microplastics',
    };
    interactiveMeshes.push(dropletMesh);

    // Internal Micro-organisms swimming inside the droplet
    const dropletMicrobes = [];
    const microbeColors = [0xCCFF00, 0x0047FF, 0xB8E600, 0x3388FF, 0xCCFF00];
    for (let i = 0; i < 7; i++) {
      const microbeGroup = new THREE.Group();
      const microbeGeo = new THREE.CapsuleGeometry(0.016, 0.045, 8, 12);
      const microbeMat = new THREE.MeshStandardMaterial({
        color: microbeColors[i % microbeColors.length],
        emissive: microbeColors[i % microbeColors.length],
        emissiveIntensity: 0.8,
        roughness: 0.3,
      });
      const microbeMesh = new THREE.Mesh(microbeGeo, microbeMat);
      microbeGroup.add(microbeMesh);

      // Random position inside the droplet radius
      const r = 0.18 * Math.cbrt(Math.random());
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      microbeGroup.position.set(
        0.5 + r * Math.sin(phi) * Math.cos(theta),
        0.65 + r * Math.sin(phi) * Math.sin(theta) * 0.7,
        0.2 + r * Math.cos(phi)
      );

      microbeGroup.userData = {
        baseX: microbeGroup.position.x,
        baseY: microbeGroup.position.y,
        baseZ: microbeGroup.position.z,
        speed: 0.8 + Math.random() * 1.5,
        phase: Math.random() * Math.PI * 2,
      };

      microscopeGroup.add(microbeGroup);
      dropletMicrobes.push(microbeGroup);
    }
    sceneStateRef.current.dropletMicrobes = dropletMicrobes;

    // --- 6. PARTICLES: CURSOR-DISPLACED FLUOROPHORE FIELD ---
    const particleCount = 1400;
    const particleGeo = new THREE.BufferGeometry();
    const positions = new Float32Array(particleCount * 3);
    const basePositions = new Float32Array(particleCount * 3);
    const velocities = new Float32Array(particleCount * 3);
    const particleColors = new Float32Array(particleCount * 3);

    const cLime = new THREE.Color(0xCCFF00);
    const cCobalt = new THREE.Color(0x0047FF);
    const cDim = new THREE.Color(0x2A3545);

    for (let i = 0; i < particleCount; i++) {
      const i3 = i * 3;
      // Volume distribution surrounding the optical path
      const px = (Math.random() - 0.3) * 6.5;
      const py = (Math.random() - 0.4) * 4.5;
      const pz = (Math.random() - 0.5) * 4.5;

      positions[i3] = px;
      positions[i3 + 1] = py;
      positions[i3 + 2] = pz;

      basePositions[i3] = px;
      basePositions[i3 + 1] = py;
      basePositions[i3 + 2] = pz;

      velocities[i3] = 0;
      velocities[i3 + 1] = 0;
      velocities[i3 + 2] = 0;

      // Color assignment
      const dice = Math.random();
      const col = dice > 0.8 ? cLime : dice > 0.6 ? cCobalt : cDim;
      particleColors[i3] = col.r;
      particleColors[i3 + 1] = col.g;
      particleColors[i3 + 2] = col.b;
    }

    particleGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    particleGeo.setAttribute('color', new THREE.BufferAttribute(particleColors, 3));

    // Crisp circular particles texture via Canvas
    const particleCanvas = document.createElement('canvas');
    particleCanvas.width = 32;
    particleCanvas.height = 32;
    const ctx = particleCanvas.getContext('2d');
    const grad = ctx.createRadialGradient(16, 16, 0, 16, 16, 16);
    grad.addColorStop(0, 'rgba(255,255,255,1)');
    grad.addColorStop(0.4, 'rgba(204,255,0,0.8)');
    grad.addColorStop(1, 'rgba(0,71,255,0)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 32, 32);
    const particleTexture = new THREE.CanvasTexture(particleCanvas);

    const particleMat = new THREE.PointsMaterial({
      size: 0.05,
      map: particleTexture,
      transparent: true,
      vertexColors: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });

    const particlesMesh = new THREE.Points(particleGeo, particleMat);
    scene.add(particlesMesh);

    sceneStateRef.current.particlesMesh = particlesMesh;
    sceneStateRef.current.particlePositions = positions;
    sceneStateRef.current.particleBasePositions = basePositions;
    sceneStateRef.current.particleVelocities = velocities;
    sceneStateRef.current.interactiveMeshes = interactiveMeshes;

    // --- 7. INTERACTION & RAYCASTING LOGIC ---
    const raycaster = new THREE.Raycaster();
    const mousePlane = new THREE.Plane(new THREE.Vector3(0, 0, 1), 0);
    const planeIntersect = new THREE.Vector3();

    const handlePointerMove = (e) => {
      const rect = container.getBoundingClientRect();
      const x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      const y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

      sceneStateRef.current.mouse.set(x, y);

      // Handle drag rotation if pointer is held down
      if (sceneStateRef.current.isDragging) {
        const deltaX = e.clientX - sceneStateRef.current.dragStart.x;
        const deltaY = e.clientY - sceneStateRef.current.dragStart.y;
        sceneStateRef.current.targetRotation.y += deltaX * 0.005;
        sceneStateRef.current.targetRotation.x = Math.max(-0.4, Math.min(0.6, sceneStateRef.current.targetRotation.x + deltaY * 0.004));
        sceneStateRef.current.dragStart = { x: e.clientX, y: e.clientY };
      } else {
        // Subtle camera parallax
        sceneStateRef.current.targetCameraPos.x = 0.2 + x * 0.45;
        sceneStateRef.current.targetCameraPos.y = 1.2 + y * 0.35;
      }

      // Raycast against interactive components
      raycaster.setFromCamera(sceneStateRef.current.mouse, camera);
      const intersects = raycaster.intersectObjects(sceneStateRef.current.interactiveMeshes, false);

      if (intersects.length > 0) {
        const topHit = intersects[0].object;
        if (topHit.userData && topHit.userData.name) {
          setHoveredComponent(topHit.userData);
          setHudCoord({ x: e.clientX - rect.left, y: e.clientY - rect.top });
        }
      } else {
        setHoveredComponent(null);
      }
    };

    const handlePointerDown = (e) => {
      sceneStateRef.current.isDragging = true;
      setIsInteracting(true);
      sceneStateRef.current.dragStart = { x: e.clientX, y: e.clientY };
    };

    const handlePointerUp = () => {
      sceneStateRef.current.isDragging = false;
      setIsInteracting(false);
    };

    // Scroll-based 3D depth transition
    const handleScroll = () => {
      const scrollY = window.scrollY;
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      const scrollProgress = Math.min(1, Math.max(0, scrollY / (docHeight || 1)));

      if (!isDropletZoomed) {
        // Smoothly adjust microscope rotation and stage elevation as user scrolls
        sceneStateRef.current.targetRotation.y = -0.4 + scrollProgress * 1.2;
        microscopeGroup.position.y = -scrollProgress * 0.4;
      }
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    container.addEventListener('pointermove', handlePointerMove);
    container.addEventListener('pointerdown', handlePointerDown);
    window.addEventListener('pointerup', handlePointerUp);

    // --- 8. ANIMATION LOOP ---
    let animationFrameId;
    let clock = new THREE.Clock();

    const animate = () => {
      animationFrameId = requestAnimationFrame(animate);
      const delta = clock.getDelta();
      const elapsedTime = clock.getElapsedTime();

      // Smooth camera interpolation
      camera.position.lerp(sceneStateRef.current.targetCameraPos, 0.06);
      sceneStateRef.current.currentLookAt.lerp(sceneStateRef.current.targetLookAt, 0.06);
      camera.lookAt(sceneStateRef.current.currentLookAt);

      // Smooth microscope rotation with damping
      sceneStateRef.current.currentRotation.x += (sceneStateRef.current.targetRotation.x - sceneStateRef.current.currentRotation.x) * 0.08;
      sceneStateRef.current.currentRotation.y += (sceneStateRef.current.targetRotation.y - sceneStateRef.current.currentRotation.y) * 0.08;
      microscopeGroup.rotation.x = sceneStateRef.current.currentRotation.x;
      microscopeGroup.rotation.y = sceneStateRef.current.currentRotation.y;

      // Surface tension breathing wobble on the water droplet
      if (dropletMesh) {
        const wobble = Math.sin(elapsedTime * 2.8) * 0.015;
        dropletMesh.scale.set(1 + wobble, 1 - wobble * 0.7, 1 + wobble);
      }

      // Brownian swimming motion of micro-organisms inside the water droplet
      dropletMicrobes.forEach((microbe) => {
        const d = microbe.userData;
        microbe.position.x = d.baseX + Math.sin(elapsedTime * d.speed + d.phase) * 0.025;
        microbe.position.y = d.baseY + Math.cos(elapsedTime * (d.speed * 1.2) + d.phase) * 0.018;
        microbe.position.z = d.baseZ + Math.sin(elapsedTime * (d.speed * 0.7) + d.phase) * 0.022;
        microbe.rotation.x = elapsedTime * d.speed;
        microbe.rotation.y = elapsedTime * (d.speed * 1.5);
      });

      // Particle physics & cursor displacement
      raycaster.setFromCamera(sceneStateRef.current.mouse, camera);
      raycaster.ray.intersectPlane(mousePlane, planeIntersect);

      const pos = sceneStateRef.current.particlePositions;
      const basePos = sceneStateRef.current.particleBasePositions;
      const vel = sceneStateRef.current.particleVelocities;

      const mouseX = planeIntersect.x;
      const mouseY = planeIntersect.y;

      for (let i = 0; i < particleCount; i++) {
        const i3 = i * 3;
        const px = pos[i3];
        const py = pos[i3 + 1];

        // Vector from cursor to particle
        const dx = px - mouseX;
        const dy = py - mouseY;
        const distSq = dx * dx + dy * dy;

        // Repulsion radius in 3D world units (cursor displacement)
        if (distSq < 1.6 && distSq > 0.0001) {
          const dist = Math.sqrt(distSq);
          const force = (1.6 - dist) * 0.06;
          vel[i3] += (dx / dist) * force;
          vel[i3 + 1] += (dy / dist) * force;
        }

        // Spring restitution towards base position + gentle fluid drift
        const returnForceX = (basePos[i3] - px) * 0.025;
        const returnForceY = (basePos[i3 + 1] - py) * 0.025;
        vel[i3] += returnForceX + Math.sin(elapsedTime + i) * 0.0004;
        vel[i3 + 1] += returnForceY + Math.cos(elapsedTime + i * 0.5) * 0.0004;

        // Damping / friction
        vel[i3] *= 0.92;
        vel[i3 + 1] *= 0.92;

        pos[i3] += vel[i3];
        pos[i3 + 1] += vel[i3 + 1];
      }
      particlesMesh.geometry.attributes.position.needsUpdate = true;

      renderer.render(scene, camera);
    };

    animate();

    // Resize handler
    const handleResize = () => {
      if (!container) return;
      const w = container.clientWidth;
      const h = container.clientHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener('resize', handleResize);

    return () => {
      cancelAnimationFrame(animationFrameId);
      window.removeEventListener('resize', handleResize);
      window.removeEventListener('scroll', handleScroll);
      container.removeEventListener('pointermove', handlePointerMove);
      container.removeEventListener('pointerdown', handlePointerDown);
      window.removeEventListener('pointerup', handlePointerUp);
      renderer.dispose();
      if (renderer.domElement && container.contains(renderer.domElement)) {
        container.removeChild(renderer.domElement);
      }
    };
  }, []);

  return (
    <div className="relative w-full h-full select-none cursor-grab active:cursor-grabbing">
      {/* 3D Canvas Mount */}
      <div ref={mountRef} className="w-full h-full" />

      {/* Real-time Technical HUD Tooltip (Triggered by 3D Raycasting) */}
      {hoveredComponent && (
        <div
          className="absolute z-30 pointer-events-none transition-all duration-75"
          style={{
            left: `${Math.min(window.innerWidth - 320, Math.max(20, hudCoord.x + 18))}px`,
            top: `${Math.min(window.innerHeight - 140, Math.max(20, hudCoord.y - 45))}px`,
          }}
        >
          <div className="relative bg-midnight-900/95 border border-lime/70 p-3 shadow-2xl backdrop-blur-md max-w-xs">
            <div className="corner-bracket-tl" />
            <div className="corner-bracket-tr" />
            <div className="corner-bracket-bl" />
            <div className="corner-bracket-br" />

            <div className="flex items-center justify-between border-b border-white/10 pb-1 mb-1.5">
              <span className="font-mono text-[9px] tracking-widest-tech uppercase text-lime font-bold">
                [OPTICAL HUD // LOCK]
              </span>
              <span className="inline-block w-1.5 h-1.5 rounded-full bg-lime animate-ping" />
            </div>

            <div className="font-heading text-xs font-semibold text-white tracking-wide uppercase mb-1">
              {hoveredComponent.name}
            </div>
            <div className="font-mono text-[11px] text-neutral-300 leading-snug mb-1">
              {hoveredComponent.spec}
            </div>
            <div className="font-mono text-[10px] text-cobalt-bright font-medium">
              {hoveredComponent.metric}
            </div>
          </div>
        </div>
      )}

      {/* Floating 3D Interaction Control Overlay */}
      <div className="absolute bottom-4 left-4 right-4 flex items-center justify-between pointer-events-none">
        <div className="pointer-events-auto flex items-center gap-2 bg-midnight-900/90 border border-white/15 px-3 py-1.5 backdrop-blur-sm">
          <span className="w-2 h-2 rounded-full bg-lime animate-pulse" />
          <span className="font-mono text-[10px] uppercase tracking-wider text-neutral-300">
            {isInteracting ? 'ORBITING INSTRUMENT' : 'DRAG TO ROTATE 360° // HOVER OPTICS'}
          </span>
        </div>

        <button
          onClick={onToggleDropletZoom}
          className="pointer-events-auto font-mono text-[10px] uppercase tracking-wider px-3 py-1.5 bg-midnight-850 hover:bg-lime hover:text-midnight-950 border border-lime text-lime transition-all duration-150 flex items-center gap-1.5 font-semibold"
        >
          <span className="inline-block w-1.5 h-1.5 bg-current" />
          {isDropletZoomed ? 'RESET TO MACRO VIEW' : 'INSPECT DROPLET INTERIOR'}
        </button>
      </div>

      {/* Top right coordinate reticle HUD */}
      <div className="absolute top-4 right-4 font-mono text-[10px] text-neutral-400 bg-midnight-900/80 border border-white/10 px-2.5 py-1.5 backdrop-blur-sm pointer-events-none space-y-0.5">
        <div className="text-lime flex justify-between gap-4">
          <span>OPTICAL RETICLE:</span>
          <span>488nm CONFOCAL</span>
        </div>
        <div className="text-neutral-400 flex justify-between gap-4">
          <span>WATER IOR:</span>
          <span className="text-white">1.3330 n</span>
        </div>
        <div className="text-neutral-400 flex justify-between gap-4">
          <span>PARALLAX:</span>
          <span className="text-cobalt-bright">ACTIVE CURSOR</span>
        </div>
      </div>
    </div>
  );
}
