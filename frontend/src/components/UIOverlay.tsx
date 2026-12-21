import { useStore } from '../store';
import { useState } from 'react';
import ChartModal from './ChartModal';

export default function UIOverlay({ store }: { store: any }) {
  const { language, birthData, setStage } = useStore();
  const [showChart, setShowChart] = useState(false);

  const handleDownloadPDF = async () => {
    if (!birthData) return;
    
    try {
      const res = await fetch('/api/report/pdf', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query_data: birthData,
          lang: language
        })
      });
      
      if (!res.ok) throw new Error('PDF Generation failed');
      
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `Jyotish_Cosmos_${birthData.name}_${language}.pdf`;
      a.click();
    } catch (e) {
      console.error(e);
      alert('Failed to generate PDF report.');
    }
  };

  const handleControlMode = async (mode: 'gyro' | 'stereo') => {
    if (typeof (DeviceOrientationEvent as any).requestPermission === 'function') {
      try {
        const permissionState = await (DeviceOrientationEvent as any).requestPermission();
        if (permissionState === 'granted') {
          useStore.getState().setControlMode(mode);
        } else {
          alert('Gyroscope permission denied');
        }
      } catch (err) {
        console.error(err);
      }
    } else {
      useStore.getState().setControlMode(mode);
    }
  };

  return (
    <>
      <div style={{ position: 'absolute', top: 0, left: 0, width: '100%', pointerEvents: 'none', zIndex: 10, padding: '20px', boxSizing: 'border-box', display: 'flex', justifyContent: 'space-between' }}>
        <div style={{ pointerEvents: 'auto', background: 'rgba(0,0,0,0.5)', padding: '10px', borderRadius: '5px', color: 'white' }}>
          <h2>{birthData?.name}</h2>
          <p>{birthData?.year}-{birthData?.month}-{birthData?.day}</p>
          <div style={{ display: 'flex', gap: '5px', marginTop: '10px' }}>
            <button onClick={() => setStage('portal')} style={{ background: '#333', color: 'white', border: 'none', padding: '5px 10px', cursor: 'pointer', borderRadius: '3px' }}>
              {language === 'ta' ? 'திரும்பு' : 'Back'}
            </button>
            <button onClick={() => setShowChart(true)} style={{ background: '#9C27B0', color: 'white', border: 'none', padding: '5px 10px', cursor: 'pointer', borderRadius: '3px' }}>
              {language === 'ta' ? 'ஜாதகம்' : 'Chart'}
            </button>
          </div>
        </div>

        <div style={{ pointerEvents: 'auto', display: 'flex', flexDirection: 'column', gap: '10px', alignItems: 'flex-end' }}>
          <button onClick={handleDownloadPDF} style={{ background: '#4CAF50', color: 'white', border: 'none', padding: '15px 20px', cursor: 'pointer', borderRadius: '5px', fontSize: '1.1rem', fontWeight: 'bold' }}>
            {language === 'ta' ? 'ஜாதகத்தை பதிவிறக்கு (PDF)' : 'Download Report (PDF)'}
          </button>
          <div style={{ display: 'flex', gap: '5px' }}>
            <button onClick={() => store.enterVR()} style={{ background: '#2196F3', color: 'white', border: 'none', padding: '10px', cursor: 'pointer', borderRadius: '5px' }}>WebXR VR</button>
            <button onClick={() => store.enterAR()} style={{ background: '#FF9800', color: 'white', border: 'none', padding: '10px', cursor: 'pointer', borderRadius: '5px' }}>WebXR AR</button>
            <button onClick={() => handleControlMode('stereo')} style={{ background: '#E91E63', color: 'white', border: 'none', padding: '10px', cursor: 'pointer', borderRadius: '5px' }}>Stereo (Cardboard)</button>
            <button onClick={() => handleControlMode('gyro')} style={{ background: '#00BCD4', color: 'white', border: 'none', padding: '10px', cursor: 'pointer', borderRadius: '5px' }}>Gyro / AR Sky</button>
          </div>
        </div>
      </div>
      {showChart && <ChartModal onClose={() => setShowChart(false)} />}
    </>
  );
}
