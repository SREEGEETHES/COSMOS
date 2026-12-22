import { useStore } from '../store';
import { useState } from 'react';
import ChartModal from './ChartModal';

export default function UIOverlay({ store }: { store: any }) {
  const { language, birthData, setStage, selectedPlanet, chartData } = useStore();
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
    <div style={{
      position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
      pointerEvents: 'none', display: 'flex', flexDirection: 'column',
      justifyContent: 'space-between', fontFamily: 'Inter, sans-serif'
    }}>
      {/* Top Progress / Guided Game */}
      <div style={{
        pointerEvents: 'auto', background: 'rgba(0,0,0,0.7)',
        color: 'white', padding: '15px', textAlign: 'center',
        borderBottom: '1px solid #333'
      }}>
        <div style={{ fontSize: '12px', color: '#aaa', textTransform: 'uppercase', letterSpacing: '2px' }}>
          Step 3 of 7
        </div>
        <div style={{ fontSize: '18px', margin: '5px 0' }}>
          {language === 'ta' ? 'கிரகங்களை ஆராயுங்கள்' : 'Explore the Planets'}
        </div>
      </div>

      {/* Bottom Dock and Info Card */}
      <div style={{ pointerEvents: 'auto', padding: '20px', display: 'flex', flexDirection: 'column', gap: '15px', alignItems: 'center' }}>
        
        {/* Planet Info Card */}
        {selectedPlanet && (
          <div style={{
            background: 'rgba(20, 20, 30, 0.9)', color: 'white', padding: '20px',
            borderRadius: '16px', width: '100%', maxWidth: '350px',
            border: '1px solid #444', boxShadow: '0 4px 30px rgba(0,0,0,0.5)',
            backdropFilter: 'blur(10px)'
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

        {/* Bottom Dock */}
        <div style={{
          display: 'flex', gap: '10px', overflowX: 'auto', padding: '10px',
          background: 'rgba(0,0,0,0.8)', borderRadius: '24px', maxWidth: '100%',
          border: '1px solid #333'
        }}>
          <button onClick={() => setStage('portal')} style={dockBtnStyle}>
             {language === 'ta' ? 'திரும்பு' : 'Back'}
          </button>
          <button onClick={() => setShowChart(true)} style={dockBtnStyle}>
             {language === 'ta' ? 'ஜாதகம்' : 'Chart'}
          </button>
          <button onClick={handleDownloadPDF} style={{...dockBtnStyle, background: '#4CAF50'}}>
             PDF
          </button>
          <button onClick={() => store.enterVR()} style={dockBtnStyle}>VR</button>
          <button onClick={() => store.enterAR()} style={dockBtnStyle}>AR</button>
        </div>
      </div>

      {showChart && <ChartModal onClose={() => setShowChart(false)} />}
    </div>
  );
}

const dockBtnStyle = {
  background: '#333', color: 'white', border: 'none', padding: '12px 20px',
  cursor: 'pointer', borderRadius: '16px', fontSize: '14px', fontWeight: 'bold',
  whiteSpace: 'nowrap' as const
};
