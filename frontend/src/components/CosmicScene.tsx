import { OrbitControls, DeviceOrientationControls, Stars, Text, Line } from '@react-three/drei';
import { useStore } from '../store';
import * as THREE from 'three';
import StereoEffect from './StereoEffect';
import { useState, useRef, useEffect } from 'react';
import { useFrame, useThree } from '@react-three/fiber';

const PlanetColors: Record<string, string> = {
  Sun: '#ffaa00', Moon: '#ffffff', Mars: '#ff3300', Mercury: '#00ff00',
  Jupiter: '#ffcc00', Venus: '#ff99ff', Saturn: '#3333ff',
  Rahu: '#555555', Ketu: '#999999', Lagna: '#00ffff'
};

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

function degreeToVector3(degree: number, radius: number, yOffset: number = 0) {
  const rad = THREE.MathUtils.degToRad(degree);
  return new THREE.Vector3(Math.cos(rad) * radius, yOffset, Math.sin(rad) * radius);
}

function GazeReticle({ onSelect }: { onSelect: (name: string | null) => void }) {
  const reticleRef = useRef<THREE.Mesh>(null);
  const ringRef = useRef<THREE.Mesh>(null);
  const { camera, scene } = useThree();
  const raycaster = useRef(new THREE.Raycaster());
  const gazeTarget = useRef<string | null>(null);
  const gazeTimer = useRef<number>(0);

  useFrame((state, delta) => {
    if (!reticleRef.current || !ringRef.current) return;
    
    // Always position reticle slightly in front of the camera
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
          gazeTimer.current = 0; // reset after selection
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
  
  if (!chartData) return null;

  const planets = Object.values(chartData.planets);
  const ascendant = chartData.ascendant;

  const labels = language === 'ta' ? PlanetLabelsTa : PlanetLabelsEn;

  const handlePlanetSelect = (name: string | null) => {
    if (name !== selectedPlanet) {
      setSelectedPlanet(name);
    }
  };

  // Create Rasi boundaries
  const rasiLines = [];
  for (let i = 0; i < 12; i++) {
    const deg = i * 30;
    const p1 = degreeToVector3(deg, 40);
    const p2 = degreeToVector3(deg, 50);
    rasiLines.push(<Line key={`rasi-${i}`} points={[p1, p2]} color="#444" lineWidth={1} />);
  }

  // Create Nakshatra boundaries
  const nakLines = [];
  for (let i = 0; i < 27; i++) {
    const deg = i * (360 / 27);
    const p1 = degreeToVector3(deg, 45);
    const p2 = degreeToVector3(deg, 50);
    nakLines.push(<Line key={`nak-${i}`} points={[p1, p2]} color="#224" lineWidth={1} />);
  }

  const needsGaze = controlMode === 'stereo' || controlMode === 'gyro';

  return (
    <>
      <Stars radius={100} depth={50} count={5000} factor={4} saturation={0} fade speed={1} />
      <ambientLight intensity={0.5} />
      
      {rasiLines}
      {nakLines}
      <EclipticRing />

      {planets.map((p: any) => {
        const pos = degreeToVector3(p.norm_degree, 20);
        const isSelected = selectedPlanet === p.name;
        return (
          <group key={p.name} position={pos}>
            <mesh userData={{ planetName: p.name }} onClick={() => handlePlanetSelect(p.name)}>
              <sphereGeometry args={[isSelected ? 0.7 : 0.5, 32, 32]} />
              <meshStandardMaterial color={PlanetColors[p.name]} emissive={PlanetColors[p.name]} emissiveIntensity={isSelected ? 2 : 1} />
            </mesh>
            <Text position={[0, 1, 0]} fontSize={0.8} color="white" anchorX="center" anchorY="middle">
              {labels[p.name]}
            </Text>
            {isSelected && (
              <Text position={[0, -1, 0]} fontSize={0.5} color="#aaa" anchorX="center" anchorY="middle">
                {p.norm_degree.toFixed(1)}°
              </Text>
            )}
          </group>
        );
      })}

      {/* Lagna marker */}
      <group position={degreeToVector3(ascendant.norm_degree, 20)}>
        <mesh userData={{ planetName: 'Lagna' }} onClick={() => handlePlanetSelect('Lagna')}>
          <octahedronGeometry args={[selectedPlanet === 'Lagna' ? 0.8 : 0.6, 0]} />
          <meshStandardMaterial color={PlanetColors.Lagna} wireframe />
        </mesh>
        <Text position={[0, -1.2, 0]} fontSize={0.8} color={PlanetColors.Lagna} anchorX="center" anchorY="middle">
          {labels.Lagna}
        </Text>
      </group>

      {needsGaze && <GazeReticle onSelect={handlePlanetSelect} />}

      {controlMode === 'stereo' && <StereoEffect />}
      {(controlMode === 'gyro' || controlMode === 'stereo') ? <DeviceOrientationControls /> : <OrbitControls />}
    </>
  );
}

function EclipticRing() {
  const points = [];
  for (let i = 0; i <= 360; i += 5) {
    points.push(degreeToVector3(i, 20));
  }
  return <Line points={points} color="#333" lineWidth={2} />;
}
