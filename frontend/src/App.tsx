import { Canvas } from '@react-three/fiber';
import { OrbitControls, Stars } from '@react-three/drei';
import { useStore } from './store/index';
import Portal from './components/Portal';

function CosmicScene() {
  return (
    <>
      <Stars radius={100} depth={50} count={5000} factor={4} saturation={0} fade speed={1} />
      <ambientLight intensity={0.5} />
      
      {/* Mock Sun */}
      <mesh position={[5, 0, -10]}>
        <sphereGeometry args={[1, 32, 32]} />
        <meshStandardMaterial color="orange" emissive="orange" emissiveIntensity={2} />
      </mesh>
      
      {/* Mock Moon */}
      <mesh position={[-5, 2, -15]}>
        <sphereGeometry args={[0.8, 32, 32]} />
        <meshStandardMaterial color="white" emissive="white" emissiveIntensity={1} />
      </mesh>
      
      <OrbitControls />
    </>
  );
}

export default function App() {
  const stage = useStore((state: any) => state.stage);
  
  return (
    <div style={{ width: '100vw', height: '100vh', background: 'black' }}>
      {stage === 'portal' && <Portal />}
      <Canvas camera={{ position: [0, 0, 0], fov: 75 }}>
        {stage === 'cosmic' && <CosmicScene />}
      </Canvas>
    </div>
  );
}
