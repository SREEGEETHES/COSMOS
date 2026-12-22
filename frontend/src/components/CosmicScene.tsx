import { OrbitControls, DeviceOrientationControls, Stars, Line, useTexture } from '@react-three/drei';
import { useStore } from '../store';
import * as THREE from 'three';
import StereoEffect from './StereoEffect';
import { useState, useRef, useMemo, useEffect } from 'react';
import { useFrame, useThree } from '@react-three/fiber';

const PlanetLabelsEn: Record<string, string> = {
  Sun: 'Sun', Moon: 'Moon', Mars: 'Mars', Mercury: 'Mercury',
  Jupiter: 'Jupiter', Venus: 'Venus', Saturn: 'Saturn',
  Rahu: 'Rahu', Ketu: 'Ketu', Lagna: 'Ascendant'
};

const PlanetLabelsTa: Record<string, string> = {
  Sun: 'சூரியன்', Moon: 'சந்திரன்', Mars: 'செவ்வாய்', Mercury: 'புதன்',
  Jupiter: 'குரு', Venus: 'சுக்கிரன்', Saturn: 'சனி',
  Rahu: 'ராகு', Ketu: 'கேது', Lagna: 'லக்னம்'
};

const RasiNames = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"];

function degreeToVector3(degree: number, radius: number, yOffset: number = 0) {
  const rad = THREE.MathUtils.degToRad(-degree + 90); // Adjust to make Aries start at top or right
  return new THREE.Vector3(Math.cos(rad) * radius, yOffset, Math.sin(rad) * radius);
}

function CanvasSprite({ text, position, scale = 1 }: { text: string, position: THREE.Vector3, scale?: number }) {
  const canvas = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = 512;
    c.height = 128;
    const ctx = c.getContext('2d');
    if (ctx) {
      ctx.fillStyle = 'rgba(0, 0, 0, 0.6)';
      ctx.roundRect(0, 0, 512, 128, 20);
      ctx.fill();
      ctx.strokeStyle = '#b8892e';
      ctx.lineWidth = 4;
      ctx.stroke();
      ctx.fillStyle = 'white';
      ctx.font = 'bold 36px "Noto Sans Tamil", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(text, 256, 64);
    }
    return c;
  }, [text]);

  const texture = useMemo(() => new THREE.CanvasTexture(canvas), [canvas]);

  return (
    <sprite position={position} scale={[scale * 4, scale * 1, 1]}>
      <spriteMaterial map={texture} transparent depthTest={false} />
    </sprite>
  );
}

function Arrow({ position, color }: { position: THREE.Vector3, color: string }) {
  const ref = useRef<THREE.Group>(null);
  useFrame(({ clock }) => {
    if (ref.current) {
      ref.current.position.y = position.y + Math.sin(clock.getElapsedTime() * 5) * 0.5;
    }
  });

  return (
    <group ref={ref} position={position}>
      <mesh position={[0, 1.5, 0]}>
        <coneGeometry args={[0.4, 1, 16]} />
        <meshBasicMaterial color={color} />
      </mesh>
      <mesh position={[0, 2.5, 0]}>
        <cylinderGeometry args={[0.2, 0.2, 1, 16]} />
        <meshBasicMaterial color={color} />
      </mesh>
    </group>
  );
}

function GazeReticle({ onSelect }: { onSelect: (name: string | null) => void }) {
  const reticleRef = useRef<THREE.Mesh>(null);
  const ringRef = useRef<THREE.Mesh>(null);
  const { camera, scene } = useThree();
  const raycaster = useRef(new THREE.Raycaster());
  const gazeTarget = useRef<string | null>(null);
  const gazeTimer = useRef<number>(0);

  useFrame((_, delta) => {
    if (!reticleRef.current || !ringRef.current) return;
    
    const dist = 2;
    camera.getWorldDirection(raycaster.current.ray.direction);
    raycaster.current.ray.origin.copy(camera.position);

    reticleRef.current.position.copy(camera.position).add(raycaster.current.ray.direction.clone().multiplyScalar(dist));
    reticleRef.current.quaternion.copy(camera.quaternion);

    const intersects = raycaster.current.intersectObjects(scene.children, true);
    let hitPlanet: string | null = null;
    
    for (let i = 0; i < intersects.length; i++) {
      const obj = intersects[i].object;
      if (obj.userData && obj.userData.planetName) {
        hitPlanet = obj.userData.planetName;
        break;
      }
    }

    if (hitPlanet) {
      if (gazeTarget.current === hitPlanet) {
        gazeTimer.current += delta;
        const progress = Math.min(gazeTimer.current / 1.5, 1);
        ringRef.current.scale.setScalar(1 + progress * 0.5);
        (ringRef.current.material as THREE.MeshBasicMaterial).opacity = 0.5 + progress * 0.5;
        (ringRef.current.material as THREE.MeshBasicMaterial).color.set('#00ff00');
        
        if (gazeTimer.current >= 1.5) {
          onSelect(hitPlanet);
          gazeTimer.current = 0;
        }
      } else {
        gazeTarget.current = hitPlanet;
        gazeTimer.current = 0;
      }
    } else {
      gazeTarget.current = null;
      gazeTimer.current = 0;
      ringRef.current.scale.setScalar(1);
      (ringRef.current.material as THREE.MeshBasicMaterial).opacity = 0.3;
      (ringRef.current.material as THREE.MeshBasicMaterial).color.set('#ffffff');
    }
  });

  return (
    <group ref={reticleRef}>
      <mesh>
        <circleGeometry args={[0.01, 32]} />
        <meshBasicMaterial color="#ffffff" transparent opacity={0.8} depthTest={false} />
      </mesh>
      <mesh ref={ringRef}>
        <ringGeometry args={[0.02, 0.025, 32]} />
        <meshBasicMaterial color="#ffffff" transparent opacity={0.3} depthTest={false} />
      </mesh>
    </group>
  );
}

export default function CosmicScene() {
  const { chartData, language, controlMode } = useStore();
  const [selectedPlanet, setSelectedPlanet] = useState<string | null>(null);
  
  const textures = useTexture({
    sun: '/textures/sun.jpg',
    moon: '/textures/moon.jpg',
    mercury: '/textures/mercury.jpg',
    venus: '/textures/venus.jpg',
    mars: '/textures/mars.jpg',
    jupiter: '/textures/jupiter.jpg',
    saturn: '/textures/saturn.jpg',
    ring: '/textures/saturn_ring.png',
    milky_way: '/textures/milky_way.jpg'
  });

  const { camera } = useThree();

  useEffect(() => {
    if (selectedPlanet && chartData) {
      let degree = 0;
      if (selectedPlanet === 'Lagna') {
        degree = chartData.ascendant.norm_degree;
      } else {
        degree = chartData.planets[selectedPlanet].norm_degree;
      }
      const targetPos = degreeToVector3(degree, 15);
      
      // Basic camera animation logic could go here; skipping for brevity and letting orbit controls handle.
    }
  }, [selectedPlanet, chartData]);

  if (!chartData) return null;

  const planets = Object.values(chartData.planets);
  const ascendant = chartData.ascendant;

  const labels = language === 'ta' ? PlanetLabelsTa : PlanetLabelsEn;

  const handlePlanetSelect = (name: string | null) => {
    if (name) {
      setSelectedPlanet(name);
      useStore.getState().setSelectedPlanet(name); // Ensure global state knows
    }
  };

  const rasiLines = [];
  for (let i = 0; i < 12; i++) {
    const deg = i * 30;
    const p1 = degreeToVector3(deg, 30);
    const p2 = degreeToVector3(deg, 50);
    rasiLines.push(<Line key={`rasi-${i}`} points={[p1, p2]} color="#666" lineWidth={1} />);
  }

  const nakLines = [];
  for (let i = 0; i < 27; i++) {
    const deg = i * (360 / 27);
    const p1 = degreeToVector3(deg, 45);
    const p2 = degreeToVector3(deg, 50);
    nakLines.push(<Line key={`nak-${i}`} points={[p1, p2]} color="#333" lineWidth={1} />);
  }

  const needsGaze = controlMode === 'stereo' || controlMode === 'gyro';

  return (
    <>
      <mesh>
        <sphereGeometry args={[100, 32, 32]} />
        <meshBasicMaterial map={textures.milky_way} side={THREE.BackSide} />
      </mesh>
      
      <Stars radius={90} depth={50} count={3000} factor={4} saturation={0} fade speed={1} />
      <ambientLight intensity={0.5} />
      <pointLight position={[0, 0, 0]} intensity={2} color="#fff" />
      
      {rasiLines}
      {nakLines}

      {/* Rasi Names */}
      {RasiNames.map((name, i) => {
        const pos = degreeToVector3(i * 30 + 15, 35);
        return <CanvasSprite key={name} text={name} position={pos} scale={2} />;
      })}

      {planets.map((p: any) => {
        const pos = degreeToVector3(p.norm_degree, 20);
        const isSelected = selectedPlanet === p.name;
        
        let map = textures.sun;
        let isNode = false;
        
        switch (p.name) {
          case 'Sun': map = textures.sun; break;
          case 'Moon': map = textures.moon; break;
          case 'Mars': map = textures.mars; break;
          case 'Mercury': map = textures.mercury; break;
          case 'Jupiter': map = textures.jupiter; break;
          case 'Venus': map = textures.venus; break;
          case 'Saturn': map = textures.saturn; break;
          case 'Rahu': isNode = true; break;
          case 'Ketu': isNode = true; break;
        }

        const degInt = Math.floor(p.norm_degree % 30);
        const minInt = Math.floor(((p.norm_degree % 30) - degInt) * 60);
        const labelText = `${labels[p.name]} ${degInt}°${minInt}′ ${RasiNames[Math.floor(p.norm_degree / 30)]} · H${p.house || 1}`;

        // Determine if ally or challenger (using mock logic for now, or based on dignity)
        const isAlly = p.dignity === 'Exalted' || p.dignity === 'Own' || p.dignity === 'Friend';
        const isChallenger = p.dignity === 'Debilitated' || p.dignity === 'Enemy';

        return (
          <group key={p.name} position={pos}>
            {isNode ? (
              <mesh userData={{ planetName: p.name }} onClick={() => handlePlanetSelect(p.name)}>
                <sphereGeometry args={[isSelected ? 1.2 : 1, 32, 32]} />
                <meshBasicMaterial color={p.name === 'Rahu' ? '#333' : '#666'} transparent opacity={0.6} />
              </mesh>
            ) : (
              <mesh userData={{ planetName: p.name }} onClick={() => handlePlanetSelect(p.name)}>
                <sphereGeometry args={[isSelected ? 1.5 : 1.2, 64, 64]} />
                {p.name === 'Sun' ? (
                   <meshBasicMaterial map={map} />
                ) : (
                   <meshStandardMaterial map={map} roughness={0.5} />
                )}
              </mesh>
            )}

            {p.name === 'Saturn' && (
              <mesh rotation={[Math.PI / 2.5, 0, 0]}>
                <ringGeometry args={[1.5, 2.5, 64]} />
                <meshBasicMaterial map={textures.ring} side={THREE.DoubleSide} transparent opacity={0.8} />
              </mesh>
            )}

            <CanvasSprite text={labelText} position={new THREE.Vector3(0, -2, 0)} scale={1.5} />

            {isAlly && <Arrow position={new THREE.Vector3(0, 2, 0)} color="#00ff00" />}
            {isChallenger && <Arrow position={new THREE.Vector3(0, 2, 0)} color="#ff0000" />}
          </group>
        );
      })}

      <group position={degreeToVector3(ascendant.norm_degree, 20)}>
        <mesh userData={{ planetName: 'Lagna' }} onClick={() => handlePlanetSelect('Lagna')}>
          <octahedronGeometry args={[selectedPlanet === 'Lagna' ? 1.2 : 1.0, 0]} />
          <meshBasicMaterial color="#b8892e" wireframe />
        </mesh>
        <CanvasSprite text={`${labels.Lagna} ${Math.floor(ascendant.norm_degree % 30)}°${Math.floor(((ascendant.norm_degree % 30) - Math.floor(ascendant.norm_degree % 30)) * 60)}′`} position={new THREE.Vector3(0, -2, 0)} scale={1.5} />
      </group>

      {needsGaze && <GazeReticle onSelect={handlePlanetSelect} />}

      {controlMode === 'stereo' && <StereoEffect />}
      {(controlMode === 'gyro' || controlMode === 'stereo') ? <DeviceOrientationControls /> : <OrbitControls enablePan={false} minDistance={1} maxDistance={40} />}
    </>
  );
}
