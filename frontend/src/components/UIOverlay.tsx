import { useStore } from '../store';
import { useState } from 'react';
import ChartModal from './ChartModal';

export default function UIOverlay() {
  const { language, setLanguage, birthData, setStage, selectedPlanet, chartData, guidedStage, setGuidedStage, controlMode, setControlMode } = useStore();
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

  const planetInfo = selectedPlanet && selectedPlanet !== 'Lagna' ? chartData?.planets[selectedPlanet] : null;

  return (
    <>
      {controlMode !== 'orbit' && (
        <div style={{ position: 'fixed', top: '20px', left: '20px', zIndex: 10000 }}>
          <button 
            id={`btn-exit-${controlMode}`}
            onClick={() => setControlMode('orbit')}
            style={{ ...dockBtnStyle, background: '#e53935' }}
          >
            {controlMode === 'stereo' ? 'Exit VR' : 'Exit AR'}
          </button>
        </div>
      )}

      {controlMode === 'orbit' && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0,
          pointerEvents: 'auto', background: 'rgba(0,0,0,0.7)',
          color: 'white', padding: '15px', display: 'flex', justifyContent: 'space-between', alignItems: 'center',
          borderBottom: '1px solid #333', zIndex: 9999
        }}>
          <div style={{ textAlign: 'left' }}>
            <div style={{ fontSize: '14px', fontWeight: 'bold' }}>{birthData?.name} - Step {guidedStage} of 7</div>
            <div style={{ fontSize: '12px', color: '#aaa', textTransform: 'uppercase', letterSpacing: '1px', marginTop: '4px' }}>
              {language === 'ta' ? 'கிரகங்களை ஆராயுங்கள்' : 'Explore the Planets'}
            </div>
          </div>
          <div style={{ display: 'flex', gap: '5px' }}>
            <button aria-label="Tamil Language" onClick={() => setLanguage('ta')} style={{ background: language === 'ta' ? '#4CAF50' : '#333', color: 'white', border: 'none', padding: '5px 10px', borderRadius: '5px', cursor: 'pointer', fontSize: '12px' }}>ta</button>
            <button aria-label="English Language" onClick={() => setLanguage('en')} style={{ background: language === 'en' ? '#4CAF50' : '#333', color: 'white', border: 'none', padding: '5px 10px', borderRadius: '5px', cursor: 'pointer', fontSize: '12px' }}>en</button>
          </div>
        </div>
      )}

      <div style={{
        position: 'fixed', top: '80px', left: '20px', right: '20px',
        pointerEvents: 'none', display: 'flex', flexDirection: 'column',
        alignItems: 'center', zIndex: 50
      }}>
        {selectedPlanet && (
          <div style={{
            background: 'rgba(20, 20, 30, 0.9)', color: 'white', padding: '20px',
            borderRadius: '16px', width: '100%', maxWidth: '350px',
            border: '1px solid #444', boxShadow: '0 4px 30px rgba(0,0,0,0.5)',
            backdropFilter: 'blur(10px)', pointerEvents: 'auto'
          }}>
            <h3 style={{ margin: '0 0 10px 0', fontSize: '24px', color: '#e6c36a' }}>
              {language === 'ta' ? (selectedPlanet === 'Lagna' ? 'லக்னம்' : selectedPlanet) : selectedPlanet}
            </h3>
            {planetInfo && (
              <div style={{ fontSize: '14px', color: '#cfd4ff', lineHeight: '1.6' }}>
                <div>Sign: {planetInfo.sign} ({planetInfo.norm_degree.toFixed(2)}°)</div>
                <div>House: {planetInfo.house}</div>
                <div>Nakshatra: {planetInfo.nakshatra} (Pada {planetInfo.pada})</div>
                <div>Dignity: {planetInfo.dignity}</div>
                <div style={{ marginTop: '10px', color: '#fff' }}>
                  {language === 'ta' 
                    ? 'இது உங்கள் மனதையும் செயல்களையும் பாதிக்கும் ஒரு முக்கிய கிரகமாகும்.'
                    : 'This planet plays a major role in shaping your inner world and outer actions.'}
                </div>
              </div>
            )}
            {selectedPlanet === 'Lagna' && (
              <div style={{ fontSize: '14px', color: '#cfd4ff', lineHeight: '1.6' }}>
                <div>Sign: {chartData.ascendant.sign} ({chartData.ascendant.norm_degree.toFixed(2)}°)</div>
                <div style={{ marginTop: '10px', color: '#fff' }}>
                  {language === 'ta' 
                    ? 'லக்னம் உங்கள் உடலையும், வாழ்வின் பாதையையும் குறிக்கிறது.'
                    : 'The Ascendant represents your physical body and the path you walk in this life.'}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {controlMode === 'orbit' && (
        <div style={{
          position: 'fixed', bottom: 0, left: 0, right: 0, zIndex: 9999,
          paddingBottom: 'env(safe-area-inset-bottom)',
          pointerEvents: 'none', display: 'flex', flexDirection: 'column',
          alignItems: 'center', padding: '20px'
        }}>
          <div style={{
            display: 'flex', gap: '10px', overflowX: 'auto', padding: '10px',
            background: 'rgba(0,0,0,0.8)', borderRadius: '24px', maxWidth: '100%',
            border: '1px solid #333', pointerEvents: 'auto',
            scrollbarWidth: 'none', msOverflowStyle: 'none', touchAction: 'manipulation'
          }}>
            <button id="btn-next-stage" onClick={() => setGuidedStage(guidedStage < 7 ? guidedStage + 1 : 2)} style={dockBtnStyle}>
               {language === 'ta' ? 'அடுத்து' : 'Next / Stage'}
            </button>
            <button id="btn-vr-mode" onClick={() => setControlMode('stereo')} style={dockBtnStyle}>VR Mode</button>
            <button id="btn-ar-sky" onClick={() => setControlMode('gyro')} style={dockBtnStyle}>AR Sky</button>
            <button id="btn-2d-chart" onClick={() => setShowChart(true)} style={dockBtnStyle}>
               {language === 'ta' ? 'ஜாதகம்' : '2D Chart'}
            </button>
            <button id="btn-pdf-report" onClick={handleDownloadPDF} style={{...dockBtnStyle, background: '#4CAF50'}}>
               PDF Report
            </button>
            <button id="btn-back" onClick={() => setStage('portal')} style={{...dockBtnStyle, background: '#e53935'}}>
               {language === 'ta' ? 'திரும்பு' : 'Back'}
            </button>
          </div>
        </div>
      )}

      {showChart && <ChartModal onClose={() => setShowChart(false)} />}
    </>
  );
}

const dockBtnStyle = {
  background: '#333', color: 'white', border: 'none', padding: '12px 20px',
  cursor: 'pointer', borderRadius: '16px', fontSize: '14px', fontWeight: 'bold',
  whiteSpace: 'nowrap' as const, minHeight: '44px'
};
