import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Sliders, Zap, Shield, Thermometer, FlaskConical, Loader2 } from 'lucide-react';
import { authService, materialService } from '../services/api';

const Dashboard = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [formData, setFormData] = useState({
    bandgap: 2.5,
    stability: 0.8,
    conductivity: 90.0,
    temperature: ''
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    // Validation
    if (formData.temperature && parseFloat(formData.temperature) < 0) {
      setError("Temperature cannot be negative.");
      setLoading(false);
      return;
    }

    try {
      const payload = {
        bandgap: parseFloat(formData.bandgap),
        stability: parseFloat(formData.stability),
        conductivity: parseFloat(formData.conductivity),
      };

      // We only include temperature if backend supports it later. Currently omitted.

      const result = await materialService.generateMaterials(payload);
      const userEmail = authService.getCurrentUserEmail();

      if (userEmail) {
        try {
          await materialService.saveResults({
            user_email: userEmail,
            input_parameters: payload,
            generated_materials: result.materials.map((material) => ({
              composition: material.composition,
              bandgap: material.bandgap,
              stability: material.stability,
              conductivity: material.conductivity,
              score: material.match_score ?? material.score ?? 0,
            })),
          });
        } catch (saveError) {
          console.error('History save failed:', saveError);
        }
      }

      navigate('/results', { state: { materials: result.materials, parameters: formData } });
    } catch (err) {
      setError("Failed to connect to the prediction API. Please ensure the backend server is running.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="pt-28 pb-20 min-h-screen flex items-center justify-center relative z-10">
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[600px] bg-blue-600/10 rounded-full mix-blend-screen filter blur-[120px] pointer-events-none" />
      
      <div className="w-full max-w-2xl px-4">
        <div className="bg-[#151e32]/80 backdrop-blur-xl border border-white/10 rounded-3xl p-8 sm:p-12 shadow-[0_0_50px_rgba(0,0,0,0.5)]">
          <div className="text-center mb-10">
            <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-emerald-400 bg-clip-text text-transparent mb-3">
              Material Discovery Engine
            </h1>
            <p className="text-gray-400 text-sm">
              Input the desired physical and chemical properties to generate candidate materials.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-8">
            {/* Error Message */}
            {error && (
              <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-xl flex items-center gap-3 text-red-400 text-sm">
                <Shield className="w-5 h-5 shrink-0" />
                {error}
              </div>
            )}

            {/* Bandgap Slider */}
            <div className="space-y-3">
              <label className="flex items-center justify-between text-sm font-medium text-gray-300">
                <div className="flex items-center gap-2">
                  <Zap className="w-4 h-4 text-blue-400" />
                  Bandgap Range (eV)
                </div>
                <span className="text-blue-400 font-mono bg-blue-500/10 px-2 py-1 rounded text-xs">
                  {formData.bandgap} eV
                </span>
              </label>
              <input
                type="range"
                name="bandgap"
                min="0"
                max="5"
                step="0.1"
                value={formData.bandgap}
                onChange={handleChange}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-blue-500 hover:accent-blue-400 transition-all"
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>0</span>
                <span>5</span>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              {/* Stability Dropdown */}
              <div className="space-y-3">
                <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
                  <Shield className="w-4 h-4 text-emerald-400" />
                  Stability Class
                </label>
                <div className="relative">
                  <input
                    type="number"
                    step="0.01"
                    name="stability"
                    value={formData.stability}
                    onChange={handleChange}
                    className="w-full bg-[#0b1121] border border-white/10 text-white text-sm rounded-xl focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500 block p-3.5"
                  />
                  <div className="absolute inset-y-0 right-0 flex items-center px-4 pointer-events-none text-gray-400">
                    <Sliders className="w-4 h-4" />
                  </div>
                </div>
              </div>

              {/* Conductivity Dropdown */}
              <div className="space-y-3">
                <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
                  <Zap className="w-4 h-4 text-indigo-400" />
                  Conductivity
                </label>
                <div className="relative">
                  <input
                    type="number"
                    step="0.1"
                    name="conductivity"
                    value={formData.conductivity}
                    onChange={handleChange}
                    className="w-full bg-[#0b1121] border border-white/10 text-white text-sm rounded-xl focus:ring-2 focus:ring-indigo-500/50 focus:border-indigo-500 block p-3.5"
                  />
                  <div className="absolute inset-y-0 right-0 flex items-center px-4 pointer-events-none text-gray-400">
                    <Sliders className="w-4 h-4" />
                  </div>
                </div>
              </div>
            </div>

            {/* Temperature Input */}
            <div className="space-y-3">
              <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
                <Thermometer className="w-4 h-4 text-orange-400" />
                Temperature Resistance (K) <span className="text-gray-500 font-normal text-xs ml-auto">(Optional)</span>
              </label>
              <input
                type="number"
                name="temperature"
                placeholder="e.g. 1500"
                value={formData.temperature}
                onChange={handleChange}
                className="w-full bg-[#0b1121] border border-white/10 text-white text-sm rounded-xl focus:ring-2 focus:ring-orange-500/50 focus:border-orange-500 block p-3.5 placeholder-gray-600"
              />
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={loading}
              className={`w-full mt-8 group relative inline-flex items-center justify-center gap-2 px-8 py-4 bg-gradient-to-r from-blue-600 to-emerald-600 hover:from-blue-500 hover:to-emerald-500 text-white font-semibold rounded-xl transition-all duration-300 shadow-[0_0_20px_rgba(59,130,246,0.3)] hover:shadow-[0_0_30px_rgba(52,211,153,0.5)] ${loading ? 'opacity-70 cursor-not-allowed' : ''}`}
            >
              {loading ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <FlaskConical className="w-5 h-5 group-hover:rotate-12 transition-transform" />
              )}
              {loading ? 'Generating Materials...' : 'Generate Materials'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
