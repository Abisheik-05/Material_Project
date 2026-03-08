import React from 'react';
import { SlidersHorizontal, BrainCircuit, LineChart } from 'lucide-react';

const steps = [
  {
    icon: <SlidersHorizontal className="w-8 h-8 text-blue-400" />,
    title: "1. Input Desired Properties",
    description: "Define constraints such as bandgap, thermal conductivity, elasticity, or specific elemental compositions for your target material."
  },
  {
    icon: <BrainCircuit className="w-8 h-8 text-emerald-400" />,
    title: "2. AI Generates Candidates",
    description: "Our proprietary deep learning models explore millions of chemical spaces to identify stable crystal structures and novel compositions."
  },
  {
    icon: <LineChart className="w-8 h-8 text-indigo-400" />,
    title: "3. View Predicted Results",
    description: "Analyze candidate materials with their computed novelty scores, stability estimates, and synthesized 3D lattice visualizations."
  }
];

const HowItWorks = () => {
  return (
    <section id="discover" className="py-24 relative z-10">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-5xl font-bold mb-4">
            How <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-emerald-400">MaterialAI</span> Works
          </h2>
          <p className="text-gray-400 max-w-2xl mx-auto text-lg">
            A seamless pipeline from abstract requirements to concrete, actionable novel material structures.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {steps.map((step, index) => (
            <div 
              key={index}
              className="group relative bg-[#151e32]/50 backdrop-blur-sm border border-white/5 p-8 rounded-2xl hover:bg-[#151e32]/80 transition-all duration-500 overflow-hidden"
            >
              {/* Outer Glow on hover */}
              <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-emerald-500/10 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
              
              <div className="relative z-10">
                <div className="w-16 h-16 bg-white/5 rounded-xl flex items-center justify-center mb-6 border border-white/10 group-hover:scale-110 group-hover:rotate-3 transition-transform duration-300">
                  {step.icon}
                </div>
                <h3 className="text-xl font-semibold text-white mb-3">{step.title}</h3>
                <p className="text-gray-400 leading-relaxed text-sm">
                  {step.description}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default HowItWorks;
