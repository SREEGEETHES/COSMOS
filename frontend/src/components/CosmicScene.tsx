import { OrbitControls, DeviceOrientationControls, Stars, Text, Line } from '@react-three/drei';
import { useStore } from '../store';
import * as THREE from 'three';
import StereoEffect from './StereoEffect';

const PlanetColors: Record<string, string> = {
  Sun: '#ffaa00',
  Moon: '#ffffff',
  Mars: '#ff3300',
  Mercury: '#00ff00',
  Jupiter: '#ffcc00',
  Venus: '#ff99ff',
  Saturn: '#3333ff',
  Rahu: '#555555',
  Ketu: '#999999',
  Lagna: '#00ffff'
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

export default function CosmicScene() {
  const { chartData, language, controlMode } = useStore();
  
  if (!chartData) return null;

  const planets = Object.values(chartData.planets);
  const ascendant = chartData.ascendant;

  const labels = language === 'ta' ? PlanetLabelsTa : PlanetLabelsEn;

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

  return (
    <>
      <Stars radius={100} depth={50} count={5000} factor={4} saturation={0} fade speed={1} />
      <ambientLight intensity={0.5} />
      
      {rasiLines}
      {nakLines}

      <EclipticRing />

      {planets.map((p: any) => {
        const pos = degreeToVector3(p.norm_degree, 20);
        return (
          <group key={p.name} position={pos}>
            <mesh>
              <sphereGeometry args={[0.5, 32, 32]} />
              <meshStandardMaterial color={PlanetColors[p.name]} emissive={PlanetColors[p.name]} emissiveIntensity={1} />
            </mesh>
            <Text position={[0, 1, 0]} fontSize={0.5} color="white" anchorX="center" anchorY="middle">
              {labels[p.name]}
            </Text>
          </group>
        );
      })}

      {/* Lagna marker */}
      <group position={degreeToVector3(ascendant.norm_degree, 20)}>
        <mesh>
          <octahedronGeometry args={[0.6, 0]} />
          <meshStandardMaterial color={PlanetColors.Lagna} wireframe />
        </mesh>
        <Text position={[0, -1, 0]} fontSize={0.5} color={PlanetColors.Lagna} anchorX="center" anchorY="middle">
          {labels.Lagna}
        </Text>
      </group>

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
