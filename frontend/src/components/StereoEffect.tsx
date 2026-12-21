import { useThree, useFrame } from '@react-three/fiber';
import { StereoCamera } from 'three';
import { useMemo, useEffect } from 'react';

export default function StereoEffect() {
  const { gl, scene, camera, size } = useThree();
  const stereo = useMemo(() => new StereoCamera(), []);

  useEffect(() => {
    return () => {
      gl.setScissorTest(false);
      gl.setViewport(0, 0, size.width, size.height);
    };
  }, [gl, size]);

  useFrame(() => {
    gl.setScissorTest(true);

    stereo.update(camera as any);

    const width = size.width / 2;
    const height = size.height;

    gl.setViewport(0, 0, width, height);
    gl.setScissor(0, 0, width, height);
    gl.render(scene, stereo.cameraL);

    gl.setViewport(width, 0, width, height);
    gl.setScissor(width, 0, width, height);
    gl.render(scene, stereo.cameraR);
  }, 1);

  return null;
}
