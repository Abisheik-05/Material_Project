import React from 'react';
import { useParams, Link, useLocation } from 'react-router-dom';
import { 
  ArrowLeft, FlaskConical, Activity, Zap, 
  ShieldAlert, Sparkles, Share2, Download, Hexagon, Layers
} from 'lucide-react';
import { 
  RadialBarChart, RadialBar, 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend
} from 'recharts';
import Material3DViewer from '../components/Material3DViewer';
import { materialService } from '../services/api';

// Mock data (in a real app, this would be fetched based on the ID)
const mockMaterial = {
  id: 1,
  name: "NaFePO4",
  formula: "Sodium Iron Mophosphate",
  description: "A novel polyanionic compound identified for potential high-capacity sodium-ion battery applications with enhanced thermal stability.",
  properties: {
    bandgap: 1.48,
    formationEnergy: -2.35, // eV/atom
    stability: 0.92,
    novelty: 0.81,
    conductivity: "Medium",
    density: 3.42, // g/cm³
  },
  color: "emerald"
};

const PropertyCard = ({ icon: Icon, label, value, unit, colorClass }) => (
  <div className="bg-[#151e32]/50 border border-white/5 rounded-2xl p-5 flex items-center gap-4 hover:bg-[#151e32]/80 transition-colors">
    <div className={`p-3 rounded-xl bg-white/5 ${colorClass}`}>
      <Icon className="w-6 h-6" />
    </div>
    <div>
      <p className="text-sm text-gray-400 mb-1">{label}</p>
      <div className="text-xl font-semibold text-white font-mono">
        {value} <span className="text-sm font-normal text-gray-500">{unit}</span>
      </div>
    </div>
  </div>
);

const useMeasuredSize = () => {
  const ref = React.useRef(null);
  const [size, setSize] = React.useState({ width: 0, height: 0 });

  React.useEffect(() => {
    if (!ref.current) return undefined;

    const updateSize = () => {
      if (!ref.current) return;
      const rect = ref.current.getBoundingClientRect();
      setSize({
        width: Math.max(0, Math.floor(rect.width)),
        height: Math.max(0, Math.floor(rect.height)),
      });
    };

    updateSize();

    const observer = new ResizeObserver(updateSize);
    observer.observe(ref.current);
    window.addEventListener('resize', updateSize);

    return () => {
      observer.disconnect();
      window.removeEventListener('resize', updateSize);
    };
  }, []);

  return [ref, size];
};

const MaterialDetails = () => {
  const { id } = useParams();
  const location = useLocation();
  const parameters = location.state?.parameters;
  const stateMaterial = location.state?.material;
  const [neighbors, setNeighbors] = React.useState([]);
  const [neighborsOpen, setNeighborsOpen] = React.useState(false);
  const [neighborsLoading, setNeighborsLoading] = React.useState(false);
  const [neighborsError, setNeighborsError] = React.useState('');
  const [lineChartRef, lineChartSize] = useMeasuredSize();
  const [noveltyChartRef, noveltyChartSize] = useMeasuredSize();

  // Always start the page at the top when navigating here from Results
  React.useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' in window ? 'instant' : 'auto' });
  }, []);
  
  const getExplanation = () => {
    if (!parameters || !stateMaterial) return `A novel candidate material identified for potential applications based on multi-objective optimization.`;
    const targetBg = parseFloat(parameters.bandgap);
    const bgDiff = Math.abs(stateMaterial.bandgap - targetBg);
    const bgText = bgDiff < 0.3 ? `exceptionally close to target bandgap (${parameters.bandgap}eV)` : `with a bandgap of ${stateMaterial.bandgap.toFixed(2)}eV`;
    return `A strong candidate material synthesized dynamically because it is ${bgText} and closely matches your target stability of ${parameters.stability}.`;
  };

  const material = stateMaterial ? {
    id: stateMaterial.id,
    name: stateMaterial.name,
    formula: "Predictive Synthesis Material",
    description: getExplanation(),
    properties: {
      bandgap: stateMaterial.bandgap.toFixed(2),
      formationEnergy: -2.35,
      stability: stateMaterial.stability.toFixed(2),
      novelty: stateMaterial.novelty !== undefined ? stateMaterial.novelty : stateMaterial.score,
      match_score: stateMaterial.match_score !== undefined ? stateMaterial.match_score : stateMaterial.score,
      conductivity: stateMaterial.conductivity,
      density: 3.42,
    },
    color: stateMaterial.color || "emerald"
  } : mockMaterial;

  const handleViewNeighbors = async () => {
    if (!material?.name && !material?.formula) return;
    setNeighborsError('');
    setNeighborsLoading(true);
    try {
      const response = await materialService.getStructuralNeighbors(material.name || material.formula);
      setNeighbors(response.neighbors || []);
      setNeighborsOpen(true);
    } catch (error) {
      setNeighborsError(error.message || 'Failed to load structural neighbors');
    } finally {
      setNeighborsLoading(false);
    }
  };

  const targetBg = parameters ? parseFloat(parameters.bandgap) : 1.2;
  const targetStab = parameters && parameters.stability ? parseFloat(parameters.stability) * 3 : 2.4;

  const propertyChartData = [
    { name: 'Bandgap', value: typeof material.properties.bandgap === 'number' ? material.properties.bandgap : parseFloat(material.properties.bandgap), target: targetBg },
    { name: 'Stability', value: (typeof material.properties.stability === 'number' ? material.properties.stability : parseFloat(material.properties.stability)) * 3, target: targetStab },
    { name: 'Novelty', value: material.properties.novelty * 4, target: 1.5 },
    { name: 'Density', value: material.properties.density, target: 3.1 },
  ];

  const noveltyData = [
    { name: 'Baseline', uv: 100, fill: '#1e293b' },
    { name: 'Score', uv: material.properties.novelty * 100, fill: '#34d399' }
  ];

  return (
    <div className="pt-24 pb-20 min-h-screen relative z-10">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        
        {/* Navigation & Actions */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8">
          <Link
            to="/results"
            className="inline-flex items-center gap-2 text-sm text-gray-400 hover:text-white transition-colors"
          >
            <ArrowLeft className="w-4 h-4" /> Back to Results
          </Link>
          <div className="flex gap-3">
            <button className="inline-flex items-center gap-2 px-4 py-2 bg-white/5 hover:bg-white/10 text-white rounded-lg transition-colors border border-white/10 text-sm">
              <Share2 className="w-4 h-4" /> Share
            </button>
            <button className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600/20 hover:bg-blue-600/40 text-blue-400 rounded-lg transition-colors border border-blue-500/30 text-sm">
              <Download className="w-4 h-4" /> Export CIF
            </button>
          </div>
        </div>

        {/* Header Content */}
        <div className="bg-[#151e32]/80 backdrop-blur-xl border border-white/10 rounded-3xl p-8 mb-8 relative overflow-hidden">
          <div className={`absolute top-0 right-0 w-96 h-96 bg-${material.color}-500/10 rounded-full mix-blend-screen filter blur-[100px] pointer-events-none`} />
          <div className="relative z-10 flex flex-col md:flex-row gap-8 items-center md:items-start">
            <div className={`w-32 h-32 shrink-0 bg-[#0f172a] rounded-2xl border border-white/10 flex items-center justify-center shadow-lg`}>
              <Hexagon className={`w-16 h-16 text-${material.color}-400`} />
            </div>
            <div>
              <div className="flex items-center gap-3 mb-2">
                <h1 className="text-4xl font-bold text-white font-mono tracking-tight">{material.name}</h1>
                <span className="px-3 py-1 bg-white/10 rounded-full border border-white/10 text-xs font-semibold text-gray-300">
                  AI Generated
                </span>
              </div>
              <h2 className="text-xl text-gray-400 mb-4">{material.formula}</h2>
              <p className="text-gray-300 leading-relaxed max-w-3xl">
                {material.description}
              </p>
            </div>
          </div>
        </div>

        {/* Grid Layout for Details */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Main Properties Column */}
          <div className="lg:col-span-2 space-y-8 min-w-0">
            {/* Property Cards Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <PropertyCard 
                icon={Activity} label="Predicted Bandgap" 
                value={material.properties.bandgap} unit="eV" colorClass="text-blue-400 border-blue-400/20"
              />
              <PropertyCard 
                icon={Layers} label="Formation Energy" 
                value={material.properties.formationEnergy} unit="eV/atom" colorClass="text-purple-400 border-purple-400/20"
              />
              <PropertyCard 
                icon={ShieldAlert} label="Stability Score" 
                value={material.properties.stability} unit="/ 1.0" colorClass="text-emerald-400 border-emerald-400/20"
              />
              <PropertyCard 
                icon={Zap} label="Conductivity Level" 
                value={material.properties.conductivity} unit="" colorClass="text-yellow-400 border-yellow-400/20"
              />
            </div>

            {/* Performance Chart */}
            <div className="bg-[#151e32]/80 backdrop-blur-xl border border-white/10 rounded-3xl p-6 min-w-0">
              <h3 className="text-lg font-semibold text-white mb-6">Property Profile (Predicted vs Target)</h3>
              <div ref={lineChartRef} className="h-72 w-full min-w-0 min-h-[18rem]">
                {lineChartSize.width > 0 && lineChartSize.height > 0 && (
                  <LineChart
                    width={lineChartSize.width}
                    height={lineChartSize.height}
                    data={propertyChartData}
                    margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
                  >
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                      <XAxis dataKey="name" stroke="#9ca3af" tick={{fill: '#9ca3af'}} />
                      <YAxis stroke="#9ca3af" tick={{fill: '#9ca3af'}} />
                      <Tooltip 
                        contentStyle={{ backgroundColor: '#0f172a', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
                        itemStyle={{ color: '#fff' }}
                      />
                      <Legend />
                      <Line type="monotone" dataKey="value" name="Predicted Properties" stroke="#34d399" strokeWidth={3} dot={{r: 6, fill: '#34d399'}} activeDot={{ r: 8 }} />
                      <Line type="monotone" dataKey="target" name="Target Constraints" stroke="#6b7280" strokeWidth={2} strokeDasharray="5 5" dot={false} />
                  </LineChart>
                )}
              </div>
            </div>

            {/* 3D Visualization */}
            <div className="bg-[#151e32]/80 backdrop-blur-xl border border-white/10 rounded-3xl p-6">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h3 className="text-lg font-semibold text-white">3D Material Visualization</h3>
                  <p className="text-xs text-gray-500 mt-1">Interactive mock structure for {material.name || material.formula}</p>
                </div>
                <span className="px-3 py-1 rounded-full bg-white/5 border border-white/10 text-xs text-gray-300">
                  Orbit + Zoom enabled
                </span>
              </div>
              <Material3DViewer formula={material.name || material.formula || 'Fe2O3'} />
            </div>
          </div>

          {/* Sidebar Column */}
          <div className="space-y-8 min-w-0">
            
            {/* Novelty Score Visualization */}
            <div className="bg-[#151e32]/80 backdrop-blur-xl border border-white/10 rounded-3xl p-6 flex flex-col items-center min-w-0">
              <div className="w-full flex justify-between items-center mb-2">
                <h3 className="text-lg font-semibold text-white">Novelty Index</h3>
                <Sparkles className="w-5 h-5 text-emerald-400" />
              </div>
              <p className="text-xs text-gray-500 w-full mb-4">Unique structural arrangement probability</p>
              
              <div ref={noveltyChartRef} className="relative w-48 h-48 min-w-[12rem] min-h-[12rem]">
                {noveltyChartSize.width > 0 && noveltyChartSize.height > 0 && (
                    <RadialBarChart
                      width={noveltyChartSize.width}
                      height={noveltyChartSize.height}
                      cx="50%" cy="50%" innerRadius="70%" outerRadius="100%"
                      barSize={15} data={noveltyData} startAngle={90} endAngle={-270}
                    >
                      <RadialBar minAngle={15} background={{ fill: 'rgba(255,255,255,0.05)' }} clockWise dataKey="uv" cornerRadius={10} />
                    </RadialBarChart>
                )}
                <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
                  <span className="text-4xl font-bold text-white font-mono bg-clip-text text-transparent bg-gradient-to-br from-emerald-400 to-emerald-600">
                    {(material.properties.novelty * 100).toFixed(0)}
                  </span>
                  <span className="text-xs text-gray-400 mt-1">/ 100</span>
                </div>
              </div>
            </div>

            {/* Similar Known Materials */}
            <div className="bg-[#151e32]/80 backdrop-blur-xl border border-white/10 rounded-3xl p-6">
              <h3 className="text-lg font-semibold text-white mb-4">Similar Known Materials</h3>
              <ul className="space-y-3">
                {(neighbors.length ? neighbors.slice(0, 3) : [
                  { composition: material.name || material.formula || 'Target', similarity: 0.92, bandgap: material.properties.bandgap, stability: material.properties.stability }
                ]).map((item, idx) => (
                  <li key={`${item.composition}-${idx}`} className="flex justify-between items-center p-3 rounded-xl bg-white/5 border border-white/5 hover:border-white/10 transition-colors">
                    <div className="flex flex-col">
                      <span className="font-mono text-gray-200 text-sm">{item.composition}</span>
                      <span className="text-[11px] text-gray-500">BG {item.bandgap} eV · Stability {item.stability}</span>
                    </div>
                    <span className="text-xs font-semibold inline-flex items-center px-2 py-1 rounded bg-blue-500/10 text-blue-400">
                      {(item.similarity * 100 || 92).toFixed(0)}% match
                    </span>
                  </li>
                ))}
              </ul>
              {neighborsError && (
                <p className="mt-3 text-xs text-red-400">{neighborsError}</p>
              )}
              <button
                onClick={handleViewNeighbors}
                disabled={neighborsLoading}
                className="w-full mt-4 text-xs text-gray-400 hover:text-white transition-colors underline underline-offset-2 disabled:opacity-60"
              >
                {neighborsLoading ? 'Fetching structural neighbors...' : 'View all structural neighbors'}
              </button>
            </div>
          </div>

        </div>
      </div>

      {neighborsOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center px-4 z-50">
          <div className="bg-[#0b1121] border border-white/10 rounded-2xl shadow-2xl w-full max-w-2xl">
            <div className="flex items-center justify-between px-6 py-4 border-b border-white/5">
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-gray-500">Structural neighbors</p>
                <h4 className="text-xl font-semibold text-white">
                  {material.name || material.formula}
                </h4>
              </div>
              <button
                onClick={() => setNeighborsOpen(false)}
                className="text-gray-400 hover:text-white text-sm px-3 py-1 rounded-lg border border-white/10 hover:border-white/30 transition-colors"
              >
                Close
              </button>
            </div>

            <div className="max-h-[60vh] overflow-y-auto px-6 py-4 space-y-3">
              {neighbors.length === 0 && (
                <p className="text-sm text-gray-400">No structural neighbors found yet.</p>
              )}
              {neighbors.map((n) => (
                <div key={n.composition} className="p-3 rounded-xl bg-white/5 border border-white/5 flex items-center justify-between">
                  <div>
                    <p className="font-mono text-white text-sm">{n.composition}</p>
                    <p className="text-xs text-gray-500">Bandgap {n.bandgap} eV · Stability {n.stability} · Conductivity {n.conductivity}</p>
                  </div>
                  <div className="text-right">
                    <span className="text-sm font-semibold text-emerald-400">{(n.similarity * 100).toFixed(1)}%</span>
                    <p className="text-[11px] text-gray-500">similarity</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MaterialDetails;
