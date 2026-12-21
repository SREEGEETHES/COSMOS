import { useState } from 'react';
import { useStore } from '../store';

export default function ChartModal({ onClose }: { onClose: () => void }) {
  const { chartData, language } = useStore();
  const [style, setStyle] = useState<'south' | 'north'>('south');

  if (!chartData) return null;

  return (
    <div style={{ position: 'fixed', top: '10%', left: '10%', width: '80%', height: '80%', background: 'rgba(20, 20, 40, 0.95)', border: '2px solid #555', zIndex: 100, borderRadius: '10px', display: 'flex', flexDirection: 'column', color: 'white', padding: '20px', boxSizing: 'border-box' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '20px' }}>
        <h2>{language === 'ta' ? 'ஜாதக கட்டம்' : 'Birth Chart'}</h2>
        <div style={{ display: 'flex', gap: '10px' }}>
          <button onClick={() => setStyle('south')} style={{ background: style === 'south' ? '#4CAF50' : '#333', color: 'white', border: 'none', padding: '5px 15px', cursor: 'pointer', borderRadius: '5px' }}>South Indian</button>
          <button onClick={() => setStyle('north')} style={{ background: style === 'north' ? '#4CAF50' : '#333', color: 'white', border: 'none', padding: '5px 15px', cursor: 'pointer', borderRadius: '5px' }}>North Indian</button>
          <button onClick={onClose} style={{ background: '#f44336', color: 'white', border: 'none', padding: '5px 15px', cursor: 'pointer', borderRadius: '5px' }}>Close</button>
        </div>
      </div>
      
      <div style={{ flex: 1, display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
        {style === 'south' ? <SouthIndianChart chartData={chartData} language={language} /> : <NorthIndianChart chartData={chartData} language={language} />}
      </div>
    </div>
  );
}

function SouthIndianChart({ chartData, language }: { chartData: any, language: string }) {
  // 4x4 grid representation
  // Indices mapped to Rasi 1 (Aries) to 12 (Pisces).
  // Grid layout (row, col) from 0 to 3
  // Pisces(12) Aries(1) Taurus(2) Gemini(3)
  // Aquarius(11)                  Cancer(4)
  // Capricorn(10)                 Leo(5)
  // Sagittarius(9) Scorpio(8) Libra(7) Virgo(6)
  const gridPositions = [
    null,
    { r: 0, c: 1 }, // 1 Aries
    { r: 0, c: 2 }, // 2 Taurus
    { r: 0, c: 3 }, // 3 Gemini
    { r: 1, c: 3 }, // 4 Cancer
    { r: 2, c: 3 }, // 5 Leo
    { r: 3, c: 3 }, // 6 Virgo
    { r: 3, c: 2 }, // 7 Libra
    { r: 3, c: 1 }, // 8 Scorpio
    { r: 3, c: 0 }, // 9 Sagittarius
    { r: 2, c: 0 }, // 10 Capricorn
    { r: 1, c: 0 }, // 11 Aquarius
    { r: 0, c: 0 }, // 12 Pisces
  ];

  const contents: Record<number, string[]> = {};
  for(let i=1; i<=12; i++) contents[i] = [];

  const asc = chartData.ascendant;
  contents[asc.rasi_num].push('Lagna');

  Object.values(chartData.planets).forEach((p: any) => {
    contents[p.rasi_num].push(p.name.substring(0, 2));
  });

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 100px)', gridTemplateRows: 'repeat(4, 100px)', gap: '2px', background: 'white', border: '2px solid white' }}>
      {Array.from({ length: 16 }).map((_, i) => {
        const r = Math.floor(i / 4);
        const c = i % 4;
        
        // Is it an active cell?
        const rasiIndex = gridPositions.findIndex(pos => pos && pos.r === r && pos.c === c);
        
        if (rasiIndex === -1) {
          // Center empty cells
          return <div key={i} style={{ background: '#222' }}></div>;
        }

        return (
          <div key={i} style={{ background: '#333', color: 'white', padding: '5px', fontSize: '0.9rem', display: 'flex', flexWrap: 'wrap', gap: '5px', alignContent: 'flex-start' }}>
            {contents[rasiIndex].map((p, j) => <span key={j}>{p}</span>)}
          </div>
        );
      })}
    </div>
  );
}

function NorthIndianChart({ chartData, language }: { chartData: any, language: string }) {
  // Placeholder for North Indian chart
  return <div style={{ color: 'white' }}>North Indian Chart (WIP)</div>;
}
