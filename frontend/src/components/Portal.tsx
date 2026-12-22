import { useState, useEffect } from 'react';
import { useStore } from '../store';

export default function Portal() {
  const { language, setLanguage, setStage, setChartData, setBirthData } = useStore();
  
  const [name, setName] = useState('');
  const [date, setDate] = useState('2000-01-01');
  const [time, setTime] = useState('12:00');
  const [gender, setGender] = useState('male');
  
  const [cityQuery, setCityQuery] = useState('');
  const [places, setPlaces] = useState<any[]>([]);
  const [selectedPlace, setSelectedPlace] = useState<any | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (cityQuery.length > 2) {
      fetch(`/api/places?q=${encodeURIComponent(cityQuery)}`)
        .then(res => res.json())
        .then(data => setPlaces(data))
        .catch(err => console.error(err));
    } else {
      setPlaces([]);
    }
  }, [cityQuery]);

  const handlePlaceSelect = (place: any) => {
    setSelectedPlace(place);
    setCityQuery(`${place.name}, ${place.countrycode}`);
    setPlaces([]);
  };

  const startJourney = async () => {
    if (!name || !date || !time || !selectedPlace) {
      setError(language === 'ta' ? 'அனைத்து விவரங்களையும் நிரப்பவும்' : 'Please fill all details');
      return;
    }

    setLoading(true);
    setError('');

    const [year, month, day] = date.split('-').map(Number);
    const [hour, minute] = time.split(':').map(Number);

    const payload = {
      name,
      gender,
      year,
      month,
      day,
      hour,
      minute,
      second: 0,
      lat: selectedPlace.latitude,
      lon: selectedPlace.longitude,
      tz_str: selectedPlace.timezone
    };

    try {
      const res = await fetch('/api/chart', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (!res.ok) {
        throw new Error(await res.text());
      }
      const data = await res.json();
      setChartData(data);
      setBirthData(payload);
      setStage('cosmic');
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ position: 'absolute', zIndex: 10, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: 'white', background: 'rgba(0,0,0,0.85)', width: '100%', minHeight: '100dvh', fontFamily: 'Inter, sans-serif' }}>
      <h1 style={{ fontFamily: 'Cinzel, serif', fontSize: '3rem', marginBottom: '10px', textShadow: '0 0 10px rgba(255,255,255,0.5)' }}>
        {language === 'ta' ? 'ஜோதிட பிரபஞ்சம்' : 'Jyotish Cosmos'}
      </h1>
      <div style={{ marginBottom: '30px', display: 'flex', gap: '10px' }}>
        <button aria-label="Tamil Language" onClick={() => setLanguage('ta')} style={{ background: language === 'ta' ? '#4CAF50' : '#333', color: 'white', border: 'none', padding: '5px 15px', borderRadius: '5px', cursor: 'pointer' }}>தமிழ்</button>
        <button aria-label="English Language" onClick={() => setLanguage('en')} style={{ background: language === 'en' ? '#4CAF50' : '#333', color: 'white', border: 'none', padding: '5px 15px', borderRadius: '5px', cursor: 'pointer' }}>English</button>
      </div>
      
      <div style={{ display: 'flex', flexDirection: 'column', gap: '15px', width: '300px', background: 'rgba(255,255,255,0.1)', padding: '30px', borderRadius: '10px', backdropFilter: 'blur(10px)' }}>
        <input aria-label="Name" placeholder={language === 'ta' ? "பெயர்" : "Name"} value={name} onChange={e => setName(e.target.value)} style={inputStyle} />
        
        <select aria-label="Gender" value={gender} onChange={e => setGender(e.target.value)} style={inputStyle}>
          <option value="male">{language === 'ta' ? "ஆண்" : "Male"}</option>
          <option value="female">{language === 'ta' ? "பெண்" : "Female"}</option>
          <option value="other">{language === 'ta' ? "மற்றவை" : "Other"}</option>
        </select>
        
        <input type="date" aria-label="Birth Date" value={date} onChange={e => setDate(e.target.value)} style={inputStyle} />
        <input type="time" aria-label="Birth Time" value={time} onChange={e => setTime(e.target.value)} style={inputStyle} />
        
        <div style={{ position: 'relative' }}>
          <input 
            aria-label="Birth Place"
            placeholder={language === 'ta' ? "பிறந்த இடம்" : "Birth Place"} 
            value={cityQuery} 
            onChange={e => {
              setCityQuery(e.target.value);
              setSelectedPlace(null);
            }} 
            style={{...inputStyle, width: '100%', boxSizing: 'border-box'}} 
          />
          {places.length > 0 && (
            <ul style={{ position: 'absolute', top: '100%', left: 0, width: '100%', background: '#222', listStyle: 'none', padding: 0, margin: 0, maxHeight: '150px', overflowY: 'auto', zIndex: 20, borderRadius: '0 0 5px 5px' }}>
              {places.map((p, i) => (
                <li key={i} onClick={() => handlePlaceSelect(p)} style={{ padding: '10px', cursor: 'pointer', borderBottom: '1px solid #444' }}>
                  {p.name}, {p.countrycode}
                </li>
              ))}
            </ul>
          )}
        </div>

        {error && <div style={{ color: '#ff5555', fontSize: '0.9rem' }}>{error}</div>}

        <button aria-label="Enter Cosmos" onClick={startJourney} disabled={loading} style={{ background: '#6200ea', color: 'white', border: 'none', padding: '12px', borderRadius: '5px', cursor: 'pointer', fontSize: '1.1rem', marginTop: '10px', fontWeight: 'bold' }}>
          {loading ? '...' : (language === 'ta' ? 'பிரபஞ்சத்தில் நுழைய' : 'Enter Cosmos')}
        </button>
      </div>
    </div>
  );
}

const inputStyle = {
  padding: '10px',
  borderRadius: '5px',
  border: '1px solid #555',
  background: '#222',
  color: 'white',
  fontSize: '1rem'
};
