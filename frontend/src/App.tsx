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
    <div style={{ width: '100vw', minHeight: '100dvh', height: '100dvh', background: 'black', overflow: 'hidden', position: 'relative' }}>
      {stage === 'portal' && <Portal />}
      {stage === 'cosmic' && <UIOverlay store={store} />}
      <div style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, zIndex: 1, pointerEvents: 'none' }}>
        <Canvas camera={{ position: [0, 5, 0], fov: 75 }} style={{ pointerEvents: 'auto' }}>
          <XR store={store}>
            {stage === 'cosmic' && <CosmicScene />}
          </XR>
        </Canvas>
      </div>
    </div>
  );
}
