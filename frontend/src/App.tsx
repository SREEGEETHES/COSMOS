import { Canvas } from '@react-three/fiber';
import { useStore } from './store/index';
import Portal from './components/Portal';
import CosmicScene from './components/CosmicScene';
import UIOverlay from './components/UIOverlay';
import { XR, createXRStore } from '@react-three/xr';

const store = createXRStore();

export default function App() {
  const stage = useStore((state: any) => state.stage);
  
  return (
    <div style={{ width: '100vw', height: '100vh', background: 'black', overflow: 'hidden' }}>
      {stage === 'portal' && <Portal />}
      {stage === 'cosmic' && <UIOverlay store={store} />}
      <Canvas camera={{ position: [0, 5, 0], fov: 75 }}>
        <XR store={store}>
          {stage === 'cosmic' && <CosmicScene />}
        </XR>
      </Canvas>
    </div>
  );
}
