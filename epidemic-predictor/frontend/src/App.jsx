import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, Area, AreaChart } from 'recharts';
import { Activity, Globe, Map as MapIcon, Target, TrendingUp, AlertTriangle, Menu } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const API_URL = 'http://127.0.0.1:8001/api';

// Motion Variants
const containerVariants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { staggerChildren: 0.1 } }
};
const itemVariants = {
  hidden: { y: 20, opacity: 0 },
  visible: { y: 0, opacity: 1, transition: { type: 'spring', stiffness: 200, damping: 20 } }
};

export default function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [kpis, setKpis] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchKpis = async () => {
      try {
        const res = await axios.get(`${API_URL}/kpis`);
        setKpis(res.data);
        setLoading(false);
      } catch (e) {
        setLoading(false);
      }
    };
    fetchKpis();
  }, []);

  if (loading) return (
    <div className="flex h-screen items-center justify-center bg-[#fafafa]">
      <motion.div animate={{ opacity: [0.5, 1, 0.5] }} transition={{ repeat: Infinity, duration: 1.5 }} className="flex flex-col items-center gap-4">
        <Activity size={48} className="text-primary" />
        <span className="font-grotesk text-xl tracking-widest text-primary/80 font-bold uppercase">INITIALIZING EPOCH...</span>
      </motion.div>
    </div>
  );

  return (
    <div className="flex h-screen overflow-hidden bg-transparent">
      {/* Sidebar */}
      <aside className="w-72 glass-sidebar flex flex-col z-30 shadow-[4px_0_24px_rgba(0,0,0,0.02)]">
        <div className="p-8 pb-4">
          <motion.div initial={{ x: -20, opacity: 0 }} animate={{ x: 0, opacity: 1 }} transition={{ delay: 0.2 }}>
            <h1 className="font-grotesk text-3xl font-extrabold text-textMain tracking-tighter flex items-center gap-3">
              <div className="p-2 bg-gradient-to-tr from-primary to-accent rounded-xl shadow-lg shadow-primary/30">
                <Activity size={24} className="text-white" />
              </div>
              EPOCH.
            </h1>
            <p className="text-xs text-textMuted mt-3 font-manrope font-bold uppercase tracking-[0.2em]">Epidemic Intelligence</p>
          </motion.div>
        </div>
        
        <nav className="flex-1 px-5 space-y-3 mt-10">
          <NavItem icon={<Globe size={20}/>} label="Global Overview" active={activeTab==='overview'} onClick={() => setActiveTab('overview')} delay={0.3} />
          <NavItem icon={<TrendingUp size={20}/>} label="Country Forecast" active={activeTab==='forecast'} onClick={() => setActiveTab('forecast')} delay={0.4}/>
          <NavItem icon={<MapIcon size={20}/>} label="Risk Heatmap" active={activeTab==='heatmap'} onClick={() => setActiveTab('heatmap')} delay={0.5}/>
          <NavItem icon={<Target size={20}/>} label="Hotspot Detection" active={activeTab==='hotspot'} onClick={() => setActiveTab('hotspot')} delay={0.6}/>
        </nav>
        
        <div className="p-8">
          <div className="bg-gradient-to-br from-primary/10 to-transparent p-4 rounded-2xl border border-primary/20 flex items-center gap-3">
            <div className="relative">
              <span className="absolute inset-0 rounded-full bg-green-400 blur-[4px] animate-pulse"></span>
              <div className="w-2.5 h-2.5 bg-green-500 rounded-full relative z-10"></div>
            </div>
            <span className="font-manrope text-xs font-bold text-textMain uppercase tracking-wider">System Live</span>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto p-12 relative">
        <header className="mb-10 flex justify-between items-end">
          <motion.div initial={{ y: -20, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ delay: 0.1 }}>
            <h2 className="text-sm font-manrope text-textMuted/80 tracking-[0.15em] font-bold uppercase mb-2">Executive Summary</h2>
            <h1 className="text-5xl font-grotesk font-extrabold capitalize glow-text bg-gradient-to-r from-textMain via-slate-700 to-textMain">
              {activeTab.replace('-', ' ')}
            </h1>
          </motion.div>
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.5 }} className="text-right font-manrope text-sm text-textMuted font-medium">
            <p className="bg-surfaceHigh px-4 py-2 rounded-full border border-outline/60 shadow-sm">
              LAST SYNC: <span className="text-textMain font-bold ml-1">{kpis?.date}</span>
            </p>
          </motion.div>
        </header>

        <div className="min-h-[600px] pb-8">
          <AnimatePresence mode="wait">
            <motion.div 
              key={activeTab}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.3 }}
              className="h-full w-full"
            >
              {activeTab === 'overview' && <OverviewView kpis={kpis} onNavigate={setActiveTab} />}
              {activeTab === 'forecast' && <ForecastView />}
              {activeTab === 'heatmap' && <MapView mapUrl={`${API_URL}/map/risk`} title="Interactive Risk Choropleth" />}
              {activeTab === 'hotspot' && <MapView mapUrl={`${API_URL}/map/hotspot`} title="Geospatial Hotspot Clusters" />}
            </motion.div>
          </AnimatePresence>
        </div>
      </main>
    </div>
  );
}

// --- SUBVIEWS ---

function OverviewView({ kpis, onNavigate }) {
  const [timeline, setTimeline] = useState([]);
  
  useEffect(() => {
    axios.get(`${API_URL}/global_timeline`).then(res => setTimeline(res.data));
  }, []);

  return (
    <motion.div variants={containerVariants} initial="hidden" animate="visible">
      {/* KPIs */}
      <div className="grid grid-cols-1 md:grid-cols-2 xxl:grid-cols-4 gap-6 mb-8">
        <KpiCard label="Total Confirmed" value={kpis?.totalCases?.toLocaleString() || 0} icon={<Globe size={28}/>} color="primary" />
        <KpiCard label="Active Hotspots" value={kpis?.activeCountries || 0} icon={<Target size={28}/>} color="tertiary" />
        <KpiCard label="Average R0" value={kpis?.avgR0 || 0} icon={<Activity size={28}/>} color="secondary" />
        <KpiCard label="Critical Zones" value={kpis?.criticalCountries || 0} icon={<AlertTriangle size={28}/>} color="accent" />
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 h-[500px]">
        <motion.div variants={itemVariants} className="glass-panel p-8 rounded-3xl lg:col-span-2 flex flex-col group relative overflow-hidden">
          <div className="absolute top-0 right-0 w-64 h-64 bg-primary/5 rounded-full blur-[80px] -z-10 pointer-events-none"></div>
          
          <h3 className="font-grotesk text-2xl font-bold mb-8 text-textMain tracking-tight">Global Outbreak Trajectory</h3>
          <div className="flex-1 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={timeline} margin={{ top: 5, right: 0, left: 20, bottom: 5 }}>
                <defs>
                  <linearGradient id="colorCases" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="4 4" stroke="#e2e8f0" vertical={false} opacity={0.6} />
                <XAxis dataKey="date" stroke="#94a3b8" tick={{fontSize: 12, fontFamily: 'Manrope', fontWeight: 600}} tickMargin={12} minTickGap={50} axisLine={false} tickLine={false}/>
                <YAxis stroke="#94a3b8" tick={{fontSize: 12, fontFamily: 'Manrope', fontWeight: 600}} tickFormatter={(v) => (v/1000000).toFixed(0)+'M'} axisLine={false} tickLine={false} />
                <Tooltip 
                  contentStyle={{backgroundColor: 'rgba(255,255,255,0.9)', backdropFilter: 'blur(12px)', border: '1px solid rgba(255,255,255,0.5)', borderRadius: '12px', color: '#0f172a', boxShadow: '0 10px 25px -5px rgba(0, 0, 0, 0.1)', fontFamily: 'Manrope', fontWeight: 'bold'}}
                  itemStyle={{color: '#3b82f6', fontWeight: 800}}
                />
                <Area type="monotone" dataKey="cumulative_cases" name="Cases" stroke="#3b82f6" strokeWidth={4} fillOpacity={1} fill="url(#colorCases)" activeDot={{r: 8, fill: '#ffffff', stroke: '#3b82f6', strokeWidth: 3, boxShadow: '0 0 10px rgba(59,130,246,0.5)'}} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </motion.div>
        
        <motion.div variants={itemVariants} className="glass-panel p-8 rounded-3xl flex flex-col group relative overflow-hidden">
           <div className="absolute bottom-0 left-0 w-48 h-48 bg-secondary/5 rounded-full blur-[60px] -z-10 pointer-events-none"></div>
           
           <h3 className="font-grotesk text-2xl font-bold mb-6 text-textMain tracking-tight">Regional Intel</h3>
           <div className="flex-1 flex flex-col items-center justify-center text-textMuted text-center p-6 border-2 border-dashed border-outline/60 rounded-2xl bg-white/40">
             <div className="relative mb-6 group-hover:scale-110 transition-transform duration-500">
               <div className="absolute inset-0 bg-secondary/20 blur-xl rounded-full"></div>
               <MapIcon className="relative text-secondary z-10" size={56}/>
             </div>
             <p className="font-manrope text-base font-bold text-textMain">Interactive Geospatial Models</p>
             <p className="font-manrope text-sm font-medium mt-2 mb-8 text-textMuted/80 line-clamp-2">Explore the full global impact with real-time risk clustering.</p>
             <button onClick={() => onNavigate('heatmap')} className="w-full mb-3 px-6 py-3.5 bg-gradient-to-r from-primary to-blue-600 text-white rounded-xl font-manrope font-bold text-sm shadow-[0_8px_20px_rgba(59,130,246,0.3)] hover:shadow-[0_12px_25px_rgba(59,130,246,0.4)] hover:-translate-y-0.5 transition-all duration-300">Open Risk Map</button>
             <button onClick={() => onNavigate('forecast')} className="w-full px-6 py-3.5 bg-white border border-outline text-textMain rounded-xl font-manrope font-bold text-sm shadow-sm hover:bg-surfaceHigh transition-colors duration-300">View Forecasts</button>
           </div>
        </motion.div>
      </div>
    </motion.div>
  );
}

function ForecastView() {
  const [countries, setCountries] = useState([]);
  const [selectedCountry, setSelectedCountry] = useState('India');
  const [data, setData] = useState([]);

  useEffect(() => {
    axios.get(`${API_URL}/countries`).then(res => setCountries(res.data));
  }, []);

  useEffect(() => {
    axios.get(`${API_URL}/forecast/${selectedCountry}`).then(res => setData(res.data)).catch(e => console.error('Forecast Error:', e));
  }, [selectedCountry]);

  return (
    <motion.div variants={containerVariants} initial="hidden" animate="visible" className="flex flex-col h-full space-y-6">
      <motion.div variants={itemVariants} className="glass-panel p-5 rounded-2xl flex items-center justify-between gap-4 relative overflow-hidden">
        <div className="flex items-center gap-4 z-10">
          <label className="text-textMuted font-manrope font-extrabold uppercase text-xs tracking-[0.1em]">Select Region:</label>
          <div className="relative">
            <select 
              className="appearance-none bg-surface border-2 border-outline/60 rounded-xl pl-5 pr-12 py-2.5 text-textMain font-grotesk font-bold text-lg outline-none focus:border-primary focus:ring-4 focus:ring-primary/10 shadow-sm transition-all cursor-pointer"
              value={selectedCountry}
              onChange={(e) => setSelectedCountry(e.target.value)}
            >
              {countries.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
            <div className="absolute right-4 top-1/2 -translate-y-1/2 pointer-events-none text-textMuted">
              <svg width="12" height="8" viewBox="0 0 12 8" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M1 1.5L6 6.5L11 1.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
            </div>
          </div>
        </div>
        <div className="z-10 bg-primary/10 text-primary px-4 py-2 rounded-lg font-manrope text-sm font-bold flex items-center gap-2 border border-primary/20">
           <Activity size={16} className="animate-pulse" /> Analyzed 60 Days
        </div>
      </motion.div>

      <motion.div variants={itemVariants} className="glass-panel p-8 rounded-3xl flex flex-col mt-6 w-full relative">
        <h3 className="font-grotesk text-2xl font-bold mb-8 text-textMain tracking-tight">Multi-Model Epidemiological Forecast</h3>
        <div className="w-full h-[500px] relative">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
              <defs>
                <linearGradient id="gradProphet" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stopColor="#8b5cf6" />
                  <stop offset="100%" stopColor="#a855f7" />
                </linearGradient>
                <linearGradient id="gradSEIR" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stopColor="#f43f5e" />
                  <stop offset="100%" stopColor="#fb7185" />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="4 4" stroke="#e2e8f0" opacity={0.6} vertical={false}/>
              <XAxis dataKey="date" stroke="#94a3b8" tick={{fontSize: 12, fontFamily: 'Manrope', fontWeight: 600}} tickMargin={12} minTickGap={40} axisLine={false} tickLine={false}/>
              <YAxis stroke="#94a3b8" tick={{fontSize: 12, fontFamily: 'Manrope', fontWeight: 600}} axisLine={false} tickLine={false} />
              <Tooltip 
                contentStyle={{backgroundColor: 'rgba(255,255,255,0.95)', backdropFilter: 'blur(16px)', border: '1px solid rgba(255,255,255,1)', borderRadius: '16px', color: '#0f172a', boxShadow: '0 15px 35px -5px rgba(0, 0, 0, 0.1)', fontFamily: 'Manrope', fontWeight: 'bold'}}
              />
              <Legend verticalAlign="top" height={48} iconType="circle" wrapperStyle={{fontFamily: 'Manrope', fontWeight: 700, color: '#475569', fontSize: '14px', paddingTop: '10px'}} />
              
              <Line type="monotone" dataKey="actual" name="Historical Actuals" stroke="#cbd5e1" strokeWidth={4} dot={false} activeDot={{r:6, fill:'#cbd5e1'}} />
              <Line type="monotone" dataKey="lstm" name="LSTM Network" stroke="#0ea5e9" strokeWidth={3} strokeDasharray="6 6" dot={false} activeDot={{r:8, fill:'#0ea5e9'}}/>
              <Line type="monotone" dataKey="prophet" name="Prophet Framework" stroke="url(#gradProphet)" strokeWidth={3} strokeDasharray="6 6" dot={false} activeDot={{r:8, fill:'#8b5cf6'}}/>
              <Line type="monotone" dataKey="seir" name="SEIR Compartmental" stroke="url(#gradSEIR)" strokeWidth={4} dot={false} activeDot={{r:8, fill:'#f43f5e'}}/>
            </LineChart>
          </ResponsiveContainer>
        </div>
      </motion.div>
    </motion.div>
  );
}

function MapView({ mapUrl, title }) {
  return (
    <motion.div variants={itemVariants} className="glass-panel p-6 rounded-3xl w-full flex flex-col shadow-[0_10px_40px_-10px_rgba(0,0,0,0.05)]">
      <h3 className="font-grotesk text-2xl font-bold mb-6 text-textMain px-2 tracking-tight">{title}</h3>
      <div className="w-full h-[650px] rounded-2xl overflow-hidden border-2 border-outline/50 relative bg-[#f1f5f9] group">
         <div className="absolute inset-0 bg-transparent z-10 pointer-events-none group-hover:bg-transparent transition-all duration-300"></div>
         <iframe src={mapUrl} width="100%" height="100%" style={{border: 'none'}} title="Map" className="filter contrast-[1.05]" />
      </div>
    </motion.div>
  );
}

// --- SHARED COMPONENTS ---

function NavItem({ icon, label, active, onClick, delay=0 }) {
  return (
    <motion.button 
      initial={{ x: -20, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ delay }}
      onClick={onClick} 
      className={`relative w-full flex items-center gap-4 px-5 py-3.5 rounded-xl transition-all duration-300 font-bold overflow-hidden group ${active ? 'text-white shadow-[0_4px_15px_rgba(59,130,246,0.3)]' : 'text-textMuted hover:text-textMain hover:bg-surfaceHigh/60'}`}
    >
      {active && (
        <motion.div layoutId="navIndicator" className="absolute inset-0 bg-gradient-to-r from-primary to-blue-600 rounded-xl -z-10" transition={{ type: "spring", stiffness: 300, damping: 30 }} />
      )}
      <div className={`transition-transform duration-300 ${active ? 'scale-110' : 'group-hover:scale-110 group-hover:text-primary'}`}>{icon}</div>
      <span className="font-manrope text-[13.5px] uppercase tracking-[0.08em] whitespace-nowrap">{label}</span>
    </motion.button>
  );
}

function KpiCard({ label, value, icon, color }) {
  const colorMap = {
    primary: { gradient: 'from-blue-500 to-primary', text: 'text-primary', glow: 'shadow-blue-500/30' },
    secondary: { gradient: 'from-violet-500 to-secondary', text: 'text-secondary', glow: 'shadow-violet-500/30' },
    tertiary: { gradient: 'from-rose-500 to-tertiary', text: 'text-tertiary', glow: 'shadow-rose-500/30' },
    accent: { gradient: 'from-cyan-500 to-accent', text: 'text-accent', glow: 'shadow-cyan-500/30' }
  };
  
  const theme = colorMap[color];

  return (
    <motion.div variants={itemVariants} className="glass-panel card-hover p-7 rounded-3xl relative overflow-hidden flex items-center justify-between group">
      <div className="relative z-10 w-full">
        <div className="flex justify-between items-start mb-4">
          <p className="text-textMuted text-[13px] font-manrope font-extrabold uppercase tracking-[0.1em]">{label}</p>
          <div className={`p-3.5 rounded-2xl bg-gradient-to-br ${theme.gradient} text-white shadow-lg ${theme.glow} group-hover:scale-110 transition-transform duration-500`}>
            {icon}
          </div>
        </div>
        <h3 className="text-5xl font-grotesk font-extrabold text-textMain tracking-tight">
          {value}
        </h3>
      </div>
    </motion.div>
  );
}
