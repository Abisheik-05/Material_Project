#!/usr/bin/env python3
"""
Integration Example: Using Uncertainty-Aware Predictions
=========================================================

Demonstrates the new prediction API with uncertainty quantification.
"""

import json
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.services.property_predictor import PropertyPredictor


def format_prediction_result(composition: str, result: dict) -> str:
    """Format prediction result for display."""
    output = []
    output.append(f"\n{'='*70}")
    output.append(f"Prediction for: {composition}")
    output.append(f"{'='*70}\n")
    
    for prop_name, prop_data in result.items():
        output.append(f"{prop_name.upper().replace('_', ' ')}")
        output.append("-" * 50)
        output.append(f"  Value:          {prop_data['value']:.4f} {prop_data['unit']}")
        output.append(f"  Uncertainty:    +/- {prop_data['uncertainty']:.4f}")
        output.append(f"  95% CI:         [{prop_data['lower_bound']:.4f}, {prop_data['upper_bound']:.4f}]")
        output.append(f"  Confidence:     {prop_data['confidence']*100:.1f}%")
        
        # Confidence interpretation
        conf_level = prop_data['confidence']
        if conf_level >= 0.7:
            conf_text = "HIGH - Reliable prediction"
        elif conf_level >= 0.5:
            conf_text = "MEDIUM - Consider uncertainty range"
        else:
            conf_text = "LOW - Use with caution"
        
        output.append(f"  Assessment:     {conf_text}")
        output.append("")
    
    output.append(f"{'='*70}\n")
    return "\n".join(output)


def main():
    """Run integration example."""
    print("="*70)
    print("UNCERTAINTY-AWARE PREDICTION DEMONSTRATION")
    print("="*70)
    
    # Initialize predictor
    print("\n[1] Initializing predictor with uncertainty estimation...")
    predictor = PropertyPredictor()
    print("    [OK] Predictor loaded")
    
    # Test compositions
    test_compositions = [
        "Fe2O3",          # Iron oxide (common)
        "BaTiO3",         # Barium titanate (ferroelectric)
        "LiCoO2",         # Lithium cobalt oxide (battery cathode)
    ]
    
    print(f"\n[2] Running predictions on {len(test_compositions)} test compositions...")
    results = {}
    
    for comp in test_compositions:
        try:
            print(f"\n    Predicting: {comp}")
            result = predictor.predict(comp)
            results[comp] = result
            
            # Print formatted result
            print(format_prediction_result(comp, result))
            
        except Exception as e:
            print(f"    ERROR: {e}")
    
    # Summary statistics
    print("\n[3] Summary Statistics\n")
    
    for prop in ['band_gap', 'formation_energy', 'density']:
        confidences = [results[comp][prop]['confidence'] for comp in test_compositions if comp in results]
        if confidences:
            avg_conf = sum(confidences) / len(confidences)
            print(f"  {prop.upper().replace('_', ' ')}:")
            print(f"    Average Confidence: {avg_conf*100:.1f}%")
            print(f"    Min/Max: {min(confidences)*100:.1f}% / {max(confidences)*100:.1f}%")
    
    # Save results to JSON for inspection
    print("\n[4] Saving results to JSON...")
    output_file = Path('uncertainty_demo_results.json')
    with open(output_file, 'w') as f:
        # Convert numpy types for JSON serialization
        json_results = {}
        for comp, result in results.items():
            json_results[comp] = {}
            for prop, data in result.items():
                json_results[comp][prop] = {
                    k: float(v) if isinstance(v, (int, float)) else str(v)
                    for k, v in data.items()
                }
        json.dump(json_results, f, indent=2)
    print(f"    [OK] Results saved to {output_file}")
    
    print("\n" + "="*70)
    print("DEMONSTRATION COMPLETE")
    print("="*70)
    print("\nKey Observations:")
    print("1. Every prediction now includes uncertainty estimates")
    print("2. Confidence scores help users assess prediction reliability")
    print("3. Confidence intervals provide bounds for decision-making")
    print("4. Lower confidence = higher uncertainty = less reliable")
    print("\nNext Steps:")
    print("- Integrate PredictionPanel component in frontend")
    print("- Display confidence bars on results page")
    print("- Educate users about uncertainty interpretation")
    print("- Monitor real-world prediction reliability")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()
