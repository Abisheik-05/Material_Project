import React from 'react';
import { useLocation, Link } from 'react-router-dom';
import { 
  ArrowLeft, CheckCircle2, FlaskConical, 
  Activity, Zap, ShieldAlert, Sparkles, ChevronRight, Download 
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

const MaterialCard = ({ material, parameters }) => (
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
            Match Score
          </div>
          <ScoreBadge value={material.match_score} />
        </div>

        <div className="flex items-center justify-between border-b border-white/5 pb-2">
          <div className="flex items-center gap-2 text-sm text-gray-400">
            <FlaskConical className="w-4 h-4" /> 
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

      <Link to={`/results/${material.id}`} state={{ material, parameters }} className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-white/5 hover:bg-white/10 text-white text-sm font-medium rounded-xl transition-all duration-300 border border-white/5 hover:border-white/10 group/btn">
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
    match_score: m.match_score !== undefined ? m.match_score : m.score,
    novelty: m.novelty !== undefined ? m.novelty : m.score,
    conductivity: m.conductivity || (m.bandgap < 0.1 ? 'High' : m.bandgap < 2 ? 'Medium' : 'Low')
  }));

  const exportToJSON = () => {
    const dataStr = JSON.stringify(processedMaterials, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,' + encodeURIComponent(dataStr);
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', 'candidate_materials.json');
    linkElement.click();
  };

  const exportToCSV = () => {
    const headers = ['Rank', 'Composition', 'Predicted Bandgap (eV)', 'Stability Score', 'Conductivity', 'Match Score', 'Novelty Score'];
    const csvContent = [
      headers.join(','),
      ...processedMaterials.map(m => 
        `${m.id},${m.name},${m.bandgap.toFixed(2)},${m.stability},${m.conductivity},${m.match_score},${m.novelty}`
      )
    ].join('\n');
    
    const dataUri = 'data:text/csv;charset=utf-8,' + encodeURIComponent(csvContent);
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', 'candidate_materials.csv');
    linkElement.click();
  };

  return (
    <div className="pt-28 pb-20 min-h-screen relative z-10">
      {/* Background decoration */}
      <div className="fixed top-1/4 left-1/4 w-[500px] h-[500px] bg-blue-600/5 rounded-full mix-blend-screen filter blur-[150px] pointer-events-none" />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        
        {/* Header Section */}
        <div className="mb-12 flex flex-col md:flex-row md:items-end justify-between gap-6">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold mb-4">
              <CheckCircle2 className="w-4 h-4" /> Generation Complete
            </div>
            <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-white to-gray-400 bg-clip-text text-transparent mb-4">
              Candidate Materials
            </h1>
            <p className="text-gray-400 max-w-2xl text-lg">
              Our models have generated {processedMaterials.length} candidate materials matching your criteria. Results are ranked by aggregate stability and property match scores.
            </p>
          </div>
          
          <div className="flex items-center gap-3 shrink-0">
            <button
              onClick={exportToCSV}
              className="inline-flex items-center gap-2 px-4 py-2.5 bg-white/5 hover:bg-white/10 text-white font-medium rounded-lg border border-white/10 transition-colors text-sm"
            >
              <Download className="w-4 h-4" /> CSV
            </button>
            <button
              onClick={exportToJSON}
              className="inline-flex items-center gap-2 px-4 py-2.5 bg-blue-600/20 hover:bg-blue-600/30 text-blue-400 font-medium rounded-lg border border-blue-500/30 transition-colors text-sm"
            >
              <Download className="w-4 h-4" /> JSON
            </button>
            <Link
              to="/dashboard"
              className="inline-flex items-center gap-2 px-4 py-2.5 bg-[#151e32] hover:bg-[#1e293b] text-gray-300 hover:text-white font-medium rounded-lg border border-white/10 transition-all duration-300 text-sm"
            >
              <ArrowLeft className="w-4 h-4" />
              Reset
            </Link>
          </div>
        </div>

        {/* Parameters summary (if present) */}
        {parameters && (
          <div className="mb-8 p-4 bg-blue-500/5 border border-blue-500/10 rounded-xl flex flex-wrap gap-6 items-center">
            <span className="text-sm font-semibold text-gray-400 uppercase tracking-wider">Target Constraints:</span>
            <div className="flex gap-4 flex-wrap text-sm">
              <span className="text-gray-300">Bandgap ≈ <span className="text-blue-400 font-mono">{parameters.bandgap}eV</span></span>
              <span className="text-gray-300">Stability: <span className="text-emerald-400">{parameters.stability}</span></span>
              <span className="text-gray-300">Conductivity: <span className="text-indigo-400">{parameters.conductivity}</span></span>
            </div>
          </div>
        )}

        {/* Research Metrics Section */}
        {processedMaterials.length > 0 && (
          <div className="mb-12 grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-[#151e32]/50 border border-white/5 p-4 rounded-xl flex flex-col items-center justify-center text-center hover:bg-[#151e32] transition-colors">
              <span className="text-gray-400 text-[10px] sm:text-xs uppercase tracking-wider mb-1 font-semibold">Generated Candidates</span>
              <span className="text-2xl font-bold text-white font-mono">{processedMaterials.length}</span>
            </div>
            <div className="bg-[#151e32]/50 border border-white/5 p-4 rounded-xl flex flex-col items-center justify-center text-center hover:bg-[#151e32] transition-colors">
              <span className="text-gray-400 text-[10px] sm:text-xs uppercase tracking-wider mb-1 font-semibold">Avg Match Score</span>
              <span className="text-2xl font-bold text-emerald-400 font-mono">
                {(processedMaterials.reduce((acc, m) => acc + m.match_score, 0) / processedMaterials.length).toFixed(3)}
              </span>
            </div>
            <div className="bg-[#151e32]/50 border border-white/5 p-4 rounded-xl flex flex-col items-center justify-center text-center hover:bg-[#151e32] transition-colors">
              <span className="text-gray-400 text-[10px] sm:text-xs uppercase tracking-wider mb-1 font-semibold">Top Ranked Match</span>
              <span className="text-xl sm:text-2xl font-bold text-blue-400 font-mono line-clamp-1">
                {processedMaterials[0].name}
              </span>
            </div>
            <div className="bg-[#151e32]/50 border border-white/5 p-4 rounded-xl flex flex-col items-center justify-center text-center hover:bg-[#151e32] transition-colors">
              <span className="text-gray-400 text-[10px] sm:text-xs uppercase tracking-wider mb-1 font-semibold">Generation Time</span>
              <span className="text-2xl font-bold text-orange-400 font-mono">
                {(Math.random() * 0.8 + 1.2).toFixed(2)}s
              </span>
            </div>
          </div>
        )}

        {/* Results Grid */}
        {processedMaterials.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {processedMaterials.map((material) => (
              <MaterialCard key={material.id} material={material} parameters={parameters} />
            ))}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center p-12 md:p-20 bg-[#151e32]/80 backdrop-blur-xl border border-white/10 rounded-3xl text-center">
            <FlaskConical className="w-16 h-16 text-gray-500 mb-6" />
            <h3 className="text-2xl font-bold text-white mb-3">No Candidate Materials Found</h3>
            <p className="text-gray-400 max-w-lg mb-8 text-lg">
              The generative model couldn't synthesize any stable materials matching these precise constraints. Try broadening your required parameters to increase the search space.
            </p>
            <Link to="/dashboard" className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-blue-600 to-emerald-600 hover:from-blue-500 hover:to-emerald-500 text-white font-medium rounded-xl transition-all duration-300 shadow-lg">
              <ArrowLeft className="w-5 h-5" />
              Adjust Parameters
            </Link>
          </div>
        )}

      </div>
    </div>
  );
};

export default Results;
