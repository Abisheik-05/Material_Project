import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Clock3, FlaskConical, History as HistoryIcon, Loader2, ChevronRight } from 'lucide-react';
import { authService, materialService } from '../services/api';

const formatDateTime = (value) => {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return 'Unknown date';
  }

  return date.toLocaleString();
};

const History = () => {
  const navigate = useNavigate();
  const [historyItems, setHistoryItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchHistory = async () => {
      const email = authService.getCurrentUserEmail();

      if (!email) {
        setError('Logged-in user email not found.');
        setLoading(false);
        return;
      }

      try {
        const response = await materialService.getUserHistory(email);
        setHistoryItems(response.history || []);
      } catch (err) {
        setError(err.message || 'Unable to load history right now.');
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, []);

  const handleViewDetails = (item) => {
    navigate('/results', {
      state: {
        materials: item.generated_materials.map((material) => ({
          ...material,
          match_score: material.score,
          novelty: material.score,
        })),
        parameters: item.input_parameters,
        historyId: item._id,
        createdAt: item.created_at,
      },
    });
  };

  return (
    <div className="pt-28 pb-20 min-h-screen relative z-10">
      <div className="fixed top-1/4 right-1/4 w-[420px] h-[420px] bg-emerald-600/10 rounded-full mix-blend-screen filter blur-[130px] pointer-events-none" />

      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-10">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-semibold mb-4">
            <HistoryIcon className="w-4 h-4" />
            Materials History
          </div>
          <h1 className="text-4xl font-bold text-white mb-3">Saved Discovery Sessions</h1>
          <p className="text-gray-400 max-w-2xl">
            Review your previous search inputs, revisit top candidate materials, and reopen full results any time.
          </p>
        </div>

        {loading && (
          <div className="min-h-[280px] flex items-center justify-center bg-[#151e32]/70 border border-white/10 rounded-3xl">
            <div className="flex items-center gap-3 text-blue-400">
              <Loader2 className="w-6 h-6 animate-spin" />
              <span className="text-sm font-medium">Loading history...</span>
            </div>
          </div>
        )}

        {!loading && error && (
          <div className="p-5 bg-red-500/10 border border-red-500/20 rounded-2xl text-red-300">
            {error}
          </div>
        )}

        {!loading && !error && historyItems.length === 0 && (
          <div className="min-h-[280px] flex flex-col items-center justify-center text-center bg-[#151e32]/70 border border-white/10 rounded-3xl px-6">
            <FlaskConical className="w-14 h-14 text-gray-500 mb-5" />
            <h2 className="text-2xl font-semibold text-white mb-2">No history found</h2>
            <p className="text-gray-400 max-w-lg">
              Generate materials from the dashboard and your saved discovery sessions will appear here.
            </p>
          </div>
        )}

        {!loading && !error && historyItems.length > 0 && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {historyItems.map((item) => (
              <div
                key={item._id}
                className="bg-[#151e32]/80 backdrop-blur-xl border border-white/10 rounded-3xl p-6 shadow-[0_0_40px_rgba(0,0,0,0.25)]"
              >
                <div className="flex items-start justify-between gap-4 mb-6">
                  <div>
                    <h2 className="text-xl font-semibold text-white mb-2">Discovery Snapshot</h2>
                    <div className="flex items-center gap-2 text-sm text-gray-400">
                      <Clock3 className="w-4 h-4 text-emerald-400" />
                      {formatDateTime(item.created_at)}
                    </div>
                  </div>
                  <span className="px-3 py-1 rounded-full bg-white/5 border border-white/10 text-xs text-blue-300">
                    {item.generated_materials.length} materials
                  </span>
                </div>

                <div className="grid grid-cols-3 gap-3 mb-6">
                  <div className="bg-[#0b1121] border border-white/5 rounded-2xl p-3">
                    <p className="text-xs uppercase tracking-wide text-gray-500 mb-1">Bandgap</p>
                    <p className="text-blue-400 font-mono">{item.input_parameters.bandgap}</p>
                  </div>
                  <div className="bg-[#0b1121] border border-white/5 rounded-2xl p-3">
                    <p className="text-xs uppercase tracking-wide text-gray-500 mb-1">Stability</p>
                    <p className="text-emerald-400 font-mono">{item.input_parameters.stability}</p>
                  </div>
                  <div className="bg-[#0b1121] border border-white/5 rounded-2xl p-3">
                    <p className="text-xs uppercase tracking-wide text-gray-500 mb-1">Conductivity</p>
                    <p className="text-indigo-400 font-mono">{item.input_parameters.conductivity}</p>
                  </div>
                </div>

                <div className="mb-6">
                  <p className="text-sm font-medium text-gray-300 mb-3">Top 3 Generated Materials</p>
                  <div className="space-y-3">
                    {item.generated_materials.slice(0, 3).map((material, index) => (
                      <div
                        key={`${item._id}-${material.composition}-${index}`}
                        className="flex items-center justify-between bg-white/5 border border-white/5 rounded-2xl px-4 py-3"
                      >
                        <div>
                          <p className="text-white font-mono">{material.composition}</p>
                          <p className="text-xs text-gray-400">
                            Bandgap: {material.bandgap} | Stability: {material.stability}
                          </p>
                        </div>
                        <span className="text-sm text-amber-300 font-mono">
                          Score {material.score.toFixed(2)}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>

                <button
                  onClick={() => handleViewDetails(item)}
                  className="w-full inline-flex items-center justify-center gap-2 px-4 py-3 bg-gradient-to-r from-blue-600 to-emerald-600 hover:from-blue-500 hover:to-emerald-500 text-white font-medium rounded-2xl transition-all duration-300"
                >
                  View Details
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default History;
