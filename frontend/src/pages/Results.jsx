import React from 'react';
import { useLocation, Link } from 'react-router-dom';
import { 
  ArrowLeft, CheckCircle2, FlaskConical, 
  Activity, Zap, ShieldAlert, Sparkles, ChevronRight 
} from 'lucide-react';

// Materials are passed via route state

const ScoreBadge = ({ value, type }) => {
  let colorClass = "text-emerald-400 bg-emerald-400/10";
  if (value < 0.7) colorClass = "text-yellow-400 bg-yellow-400/10";
  if (value < 0.5) colorClass = "text-red-400 bg-red-400/10";

  return (
    <span className={`px-2 py-0.5 rounded text-xs font-mono font-medium ${colorClass}`}>
      {value.toFixed(2)}
    </span>
  );
};

const MaterialCard = ({ material }) => (
  <div className="group relative bg-[#151e32]/80 backdrop-blur-xl border border-white/5 hover:border-white/20 p-6 rounded-2xl transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_10px_40px_-10px_rgba(59,130,246,0.2)] overflow-hidden">
    {/* Background Glow */}
    <div className={`absolute top-0 right-0 w-32 h-32 bg-${material.color}-500/10 rounded-full mix-blend-screen filter blur-[50px] group-hover:bg-${material.color}-500/20 transition-all duration-500`} />
    
    <div className="relative z-10">
      <div className="flex justify-between items-start mb-6">
        <div className="flex items-center gap-3">
          <div className={`p-2 bg-${material.color}-500/10 rounded-lg border border-${material.color}-500/20`}>
            <FlaskConical className={`w-6 h-6 text-${material.color}-400`} />
          </div>
          <h3 className="text-2xl font-bold tracking-tight text-white font-mono">
            {material.name}
          </h3>
        </div>
        <div className="px-3 py-1 bg-white/5 rounded-full border border-white/10 text-xs font-medium text-gray-300">
          Rank #{material.id}
        </div>
      </div>

      <div className="space-y-4 mb-8">
        <div className="flex items-center justify-between border-b border-white/5 pb-2">
          <div className="flex items-center gap-2 text-sm text-gray-400">
            <Activity className="w-4 h-4" /> 
            Bandgap
          </div>
          <div className="font-mono text-blue-400 font-medium">
            {material.bandgap.toFixed(2)} eV
          </div>
        </div>
        
        <div className="flex items-center justify-between border-b border-white/5 pb-2">
          <div className="flex items-center gap-2 text-sm text-gray-400">
            <ShieldAlert className="w-4 h-4" /> 
            Stability
          </div>
          <ScoreBadge value={material.stability} />
        </div>

        <div className="flex items-center justify-between border-b border-white/5 pb-2">
          <div className="flex items-center gap-2 text-sm text-gray-400">
            <Sparkles className="w-4 h-4" /> 
            Novelty Score
          </div>
          <ScoreBadge value={material.novelty} />
        </div>

        <div className="flex items-center justify-between pb-2">
          <div className="flex items-center gap-2 text-sm text-gray-400">
            <Zap className="w-4 h-4" /> 
            Conductivity
          </div>
          <div className={`text-sm font-medium ${
            material.conductivity === 'High' ? 'text-emerald-400' :
            material.conductivity === 'Medium' ? 'text-blue-400' : 'text-gray-400'
          }`}>
            {material.conductivity}
          </div>
        </div>
      </div>

      <Link to={`/results/${material.id}`} className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-white/5 hover:bg-white/10 text-white text-sm font-medium rounded-xl transition-all duration-300 border border-white/5 hover:border-white/10 group/btn">
        View Details
        <ChevronRight className="w-4 h-4 text-gray-500 group-hover/btn:text-white transition-colors group-hover/btn:translate-x-1" />
      </Link>
    </div>
  </div>
);

const Results = () => {
  const location = useLocation();
  const parameters = location.state?.parameters;
  const materials = location.state?.materials || [];

  // Sort and color materials dynamically
  const colors = ['blue', 'emerald', 'indigo', 'teal', 'cyan'];
  const processedMaterials = materials.map((m, idx) => ({
    ...m,
    id: idx + 1,
    name: m.composition,
    color: colors[idx % colors.length],
    novelty: m.score, // Backend 'score' maps to 'novelty' UI field
    conductivity: m.conductivity || (m.bandgap < 0.1 ? 'High' : m.bandgap < 2 ? 'Medium' : 'Low')
  }));

  return (
    <div className="pt-28 pb-20 min-h-screen relative z-10">
      {/* Background decoration */}
      <div className="fixed top-1/4 left-1/4 w-[500px] h-[500px] bg-blue-600/5 rounded-full mix-blend-screen filter blur-[150px] pointer-events-none" />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        
        {/* Header Section */}
        <div className="mb-12 flex flex-col md:flex-row md:items-end justify-between gap-6">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold mb-4">
              <CheckCircle2 className="w-4 h-4" /> Synthesis Complete
            </div>
            <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-white to-gray-400 bg-clip-text text-transparent mb-4">
              Candidate Materials
            </h1>
            <p className="text-gray-400 max-w-2xl text-lg">
              Our models have identified {processedMaterials.length} novel structures matching your criteria. Discovered materials are ranked by aggregate stability and novelty signals.
            </p>
          </div>
          
          <Link
            to="/dashboard"
            className="inline-flex items-center gap-2 px-5 py-2.5 bg-[#151e32] hover:bg-[#1e293b] text-gray-300 hover:text-white font-medium rounded-lg border border-white/10 transition-all duration-300 shrink-0"
          >
            <ArrowLeft className="w-4 h-4" />
            Modify Parameters
          </Link>
        </div>

        {/* Parameters summary (if present) */}
        {parameters && (
          <div className="mb-12 p-4 bg-blue-500/5 border border-blue-500/10 rounded-xl flex flex-wrap gap-6 items-center">
            <span className="text-sm font-semibold text-gray-400 uppercase tracking-wider">Target Constraints:</span>
            <div className="flex gap-4 flex-wrap text-sm">
              <span className="text-gray-300">Bandgap ≈ <span className="text-blue-400 font-mono">{parameters.bandgap}eV</span></span>
              <span className="text-gray-300">Stability: <span className="text-emerald-400">{parameters.stability}</span></span>
              <span className="text-gray-300">Conductivity: <span className="text-indigo-400">{parameters.conductivity}</span></span>
            </div>
          </div>
        )}

        {/* Results Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {processedMaterials.map((material) => (
            <MaterialCard key={material.id} material={material} />
          ))}
        </div>

      </div>
    </div>
  );
};

export default Results;
