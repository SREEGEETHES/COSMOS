import { useState } from 'react';
import { useStore } from '../store';

export default function Portal() {
  const { language, setLanguage, setStage } = useStore();
  
  const [name, setName] = useState('');
  const [lat, setLat] = useState('13.0827');
  const [lon, setLon] = useState('80.2707');

  const startJourney = () => {
    // We would make an API call to /api/chart here
    setStage('cosmic');
  };

  return (
    <div style={{ position: 'absolute', zIndex: 10, padding: 20, color: 'white', background: 'rgba(0,0,0,0.8)', width: '100%', height: '100%' }}>
      <h1>{language === 'ta' ? 'ஜோதிட பிரபஞ்சம்' : 'Jyotish Cosmos'}</h1>
      <div>
        <button onClick={() => setLanguage('ta')}>தமிழ்</button>
        <button onClick={() => setLanguage('en')}>English</button>
      </div>
      
      <div style={{ marginTop: 20 }}>
        <input placeholder="Name" value={name} onChange={e => setName(e.target.value)} />
        <br />
        <input placeholder="Lat" value={lat} onChange={e => setLat(e.target.value)} />
        <br />
        <input placeholder="Lon" value={lon} onChange={e => setLon(e.target.value)} />
        <br />
        <button onClick={startJourney}>Enter Cosmos</button>
      </div>
    </div>
  );
}
