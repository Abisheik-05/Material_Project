import React from 'react';
import { AlertCircle, TrendingUp, Lock } from 'lucide-react';

/**
 * ConfidenceBars Component
 * 
 * Displays prediction values with uncertainty intervals and confidence scores
 * Shows visual bars for prediction value and confidence level
 */
const ConfidenceBars = ({ property, prediction, uncertainty, confidence, lowerBound, upperBound, unit }) => {
  // Normalize confidence score to percentage
  const confidencePercent = Math.min(confidence * 100, 100);
  
  // Determine color based on confidence
  let confidenceColor = 'from-red-500 to-red-600';
  let confidenceBgColor = 'bg-red-500/10';
  let confidenceBorderColor = 'border-red-500/20';
  
  if (confidencePercent >= 70) {
    confidenceColor = 'from-emerald-500 to-emerald-600';
    confidenceBgColor = 'bg-emerald-500/10';
    confidenceBorderColor = 'border-emerald-500/20';
  } else if (confidencePercent >= 50) {
    confidenceColor = 'from-yellow-500 to-yellow-600';
    confidenceBgColor = 'bg-yellow-500/10';
    confidenceBorderColor = 'border-yellow-500/20';
  }
  
  return (
    <div className="space-y-4 p-4 bg-white/5 rounded-xl border border-white/10">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-blue-400" />
          <h4 className="text-sm font-medium text-gray-300">{property}</h4>
        </div>
        <span className="text-xs font-mono text-gray-500">{unit}</span>
      </div>
      
      {/* Prediction Value */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-xs text-gray-400">Predicted Value</span>
          <span className="text-lg font-mono font-bold text-white">{prediction.toFixed(4)}</span>
        </div>
        <div className="h-2 bg-white/10 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-blue-500 to-cyan-500 rounded-full"
            style={{ width: `${Math.min(100, (prediction / (Math.abs(prediction) + 1)) * 100)}%` }}
          />
        </div>
      </div>
      
      {/* Uncertainty Interval */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-xs text-gray-400">Uncertainty Interval (95%)</span>
          <span className="text-xs font-mono text-gray-500">
            [{lowerBound.toFixed(4)}, {upperBound.toFixed(4)}]
          </span>
        </div>
        <div className="flex items-center gap-2 text-xs text-gray-400">
          <span>+/- {uncertainty.toFixed(4)}</span>
          <div className="flex-1 h-1 bg-white/10 rounded-full">
            <div className="h-full bg-gradient-to-r from-yellow-500 to-orange-500 rounded-full" />
          </div>
        </div>
      </div>
      
      {/* Confidence Score */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Lock className="w-3 h-3 text-gray-500" />
            <span className="text-xs text-gray-400">Confidence Score</span>
          </div>
          <span className="text-sm font-bold text-white">{confidencePercent.toFixed(0)}%</span>
        </div>
        <div className="h-2 bg-white/10 rounded-full overflow-hidden">
          <div 
            className={`h-full bg-gradient-to-r ${confidenceColor} rounded-full transition-all duration-300`}
            style={{ width: `${confidencePercent}%` }}
          />
        </div>
      </div>
      
      {/* Confidence Level Indicator */}
      <div className={`flex items-center gap-2 px-3 py-2 ${confidenceBgColor} border ${confidenceBorderColor} rounded-lg`}>
        <AlertCircle className="w-4 h-4 text-white/70" />
        <span className="text-xs text-white/70">
          {confidencePercent >= 70 
            ? 'High confidence in this prediction' 
            : confidencePercent >= 50 
            ? 'Moderate confidence - consider uncertainty range' 
            : 'Low confidence - large uncertainty expected'}
        </span>
      </div>
    </div>
  );
};

/**
 * PredictionPanel Component
 * 
 * Displays full prediction results with uncertainties for multiple properties
 */
const PredictionPanel = ({ predictions }) => {
  if (!predictions) {
    return (
      <div className="p-6 bg-white/5 rounded-xl border border-white/10">
        <p className="text-gray-400 text-sm">No predictions available</p>
      </div>
    );
  }
  
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {/* Band Gap */}
      {predictions.band_gap && (
        <ConfidenceBars
          property="Band Gap"
          prediction={predictions.band_gap.value}
          uncertainty={predictions.band_gap.uncertainty}
          confidence={predictions.band_gap.confidence}
          lowerBound={predictions.band_gap.lower_bound}
          upperBound={predictions.band_gap.upper_bound}
          unit={predictions.band_gap.unit}
        />
      )}
      
      {/* Formation Energy */}
      {predictions.formation_energy && (
        <ConfidenceBars
          property="Formation Energy"
          prediction={predictions.formation_energy.value}
          uncertainty={predictions.formation_energy.uncertainty}
          confidence={predictions.formation_energy.confidence}
          lowerBound={predictions.formation_energy.lower_bound}
          upperBound={predictions.formation_energy.upper_bound}
          unit={predictions.formation_energy.unit}
        />
      )}
      
      {/* Density */}
      {predictions.density && (
        <ConfidenceBars
          property="Density"
          prediction={predictions.density.value}
          uncertainty={predictions.density.uncertainty}
          confidence={predictions.density.confidence}
          lowerBound={predictions.density.lower_bound}
          upperBound={predictions.density.upper_bound}
          unit={predictions.density.unit}
        />
      )}
    </div>
  );
};

/**
 * UncertaintyLegend Component
 * 
 * Explains the uncertainty visualization components
 */
const UncertaintyLegend = () => {
  return (
    <div className="mt-6 p-4 bg-blue-500/5 border border-blue-500/20 rounded-xl">
      <h4 className="text-sm font-medium text-blue-400 mb-3">Understanding Uncertainty</h4>
      <div className="space-y-2 text-xs text-gray-400">
        <div className="flex items-start gap-2">
          <span className="text-blue-400 font-bold">•</span>
          <span><strong>Predicted Value:</strong> Best estimate from the ML model</span>
        </div>
        <div className="flex items-start gap-2">
          <span className="text-blue-400 font-bold">•</span>
          <span><strong>Uncertainty:</strong> Standard deviation across ensemble predictions (measures prediction reliability)</span>
        </div>
        <div className="flex items-start gap-2">
          <span className="text-blue-400 font-bold">•</span>
          <span><strong>95% Confidence Interval:</strong> Range where true value is 95% likely to fall</span>
        </div>
        <div className="flex items-start gap-2">
          <span className="text-blue-400 font-bold">•</span>
          <span><strong>Confidence Score:</strong> 0-100% measure of prediction quality (higher = more reliable)</span>
        </div>
      </div>
    </div>
  );
};

export { ConfidenceBars, PredictionPanel, UncertaintyLegend };
