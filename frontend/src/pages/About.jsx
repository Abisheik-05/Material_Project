import React from 'react';
import { 
  BookOpen, Network, Database, BrainCircuit, 
  Sparkles, Code2, Server, Globe2, Shapes
} from 'lucide-react';

const WorkflowStep = ({ icon: Icon, title, description, stepNumber, isLast }) => (
  <div className="relative flex items-start group">
    {!isLast && (
      <div className="absolute top-10 left-[1.15rem] w-px h-[calc(100%-1rem)] bg-gradient-to-b from-blue-500/30 to-emerald-500/10" />
    )}
    <div className="shrink-0 mr-6 py-2">
      <div className="relative flex items-center justify-center w-10 h-10 rounded-full bg-[#151e32] border-2 border-blue-500/30 group-hover:border-blue-400 group-hover:scale-110 shadow-[0_0_15px_rgba(59,130,246,0.2)] transition-all duration-300 z-10">
        <Icon className="w-5 h-5 text-blue-400" />
        <div className="absolute -left-12 text-sm font-bold text-gray-500 font-mono">
          0{stepNumber}
        </div>
      </div>
    </div>
    <div className="pb-12 pt-1 border-white/5 group-hover:translate-x-1 transition-transform duration-300">
      <h3 className="text-xl font-semibold text-white mb-2">{title}</h3>
      <p className="text-gray-400 leading-relaxed max-w-2xl">{description}</p>
    </div>
  </div>
);

const TechBadge = ({ icon: Icon, name, color }) => (
  <div className="flex items-center gap-3 px-5 py-3 bg-[#151e32]/80 backdrop-blur-md border border-white/5 rounded-xl hover:bg-white/5 hover:border-white/10 transition-all cursor-default">
    <Icon className={`w-5 h-5 ${color}`} />
    <span className="text-gray-200 font-medium">{name}</span>
  </div>
);

const About = () => {
  return (
    <div className="pt-28 pb-20 min-h-screen relative z-10">
      {/* Background blobs */}
      <div className="fixed top-1/4 -right-1/4 w-3/4 h-[600px] bg-blue-600/10 rounded-full mix-blend-screen filter blur-[150px] pointer-events-none" />
      <div className="fixed bottom-1/4 -left-1/4 w-3/4 h-[600px] bg-emerald-600/10 rounded-full mix-blend-screen filter blur-[150px] pointer-events-none" />

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        
        {/* Header Title */}
        <div className="text-center mb-20 fade-in">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-sm font-semibold mb-6">
            <BookOpen className="w-4 h-4" /> Research Project Documentation
          </div>
          <h1 className="text-4xl md:text-5xl lg:text-6xl font-extrabold tracking-tight text-white mb-6">
            AI System for Generating
            <span className="block mt-2 bg-gradient-to-r from-blue-400 via-indigo-400 to-emerald-400 bg-clip-text text-transparent">
              Novel Material Compositions
            </span>
          </h1>
        </div>

        {/* Project Overview Card */}
        <section className="mb-20">
          <div className="bg-[#151e32]/60 backdrop-blur-xl border border-white/10 p-8 md:p-10 rounded-3xl shadow-2xl relative overflow-hidden group hover:border-blue-500/30 transition-colors duration-500">
            <div className="absolute top-0 right-0 p-8 opacity-10 group-hover:opacity-20 transition-opacity duration-500 pointer-events-none">
              <Network className="w-32 h-32 text-blue-400" />
            </div>
            <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-3">
              <Shapes className="text-blue-400 w-6 h-6" /> Project Overview
            </h2>
            <div className="space-y-4 text-gray-300 leading-relaxed sm:text-lg">
              <p>
                The discovery of novel materials is traditionally a slow, trial-and-error driven process that can take decades from conception to commercialization. This research project aims to drastically accelerate this timeline.
              </p>
              <p>
                Our system utilizes state-of-the-art machine learning algorithms and advanced generative models to autonomously discover, design, and validate new chemical compositions based strictly on desired target properties (such as specific bandgaps, high stability, or targeted thermal conductivity). By navigating the vastness of chemical space computationally, we identify high-potential candidates long before physical synthesis begins.
              </p>
            </div>
          </div>
        </section>

        {/* Workflow Section */}
        <section className="mb-24">
          <div className="flex items-center gap-4 mb-10">
            <div className="p-3 bg-emerald-500/10 rounded-xl border border-emerald-500/20">
              <BrainCircuit className="w-6 h-6 text-emerald-400" />
            </div>
            <h2 className="text-3xl font-bold text-white">System Architecture & Workflow</h2>
          </div>
          
          <div className="ml-16 sm:ml-20">
            <WorkflowStep 
              icon={Database}
              stepNumber={1}
              title="Dataset Collection"
              description="Aggregation of hundreds of thousands of established crystal structures and their corresponding DFT (Density Functional Theory) calculated properties from datasets like the Materials Project and OQMD."
            />
            <WorkflowStep 
              icon={Network}
              stepNumber={2}
              title="Feature Engineering"
              description="Encoding complex 3D crystal structures and chemical composition formulas into machine-readable mathematical representations, primarily utilizing crystal graph architectures."
            />
            <WorkflowStep 
              icon={Shapes}
              stepNumber={3}
              title="Property Prediction"
              description="Training robust deep surrogate models to accurately map the extracted structural features to target physical and thermodynamic properties without requiring expensive simulations."
            />
            <WorkflowStep 
              icon={Sparkles}
              stepNumber={4}
              title="Generative Model Execution"
              description="Employing Variational Autoencoders (VAEs) and Generative Adversarial Networks (GANs) to explore continuous latent spaces and decode them back into valid, completely new hypothetical material structures."
            />
            <WorkflowStep 
              icon={BookOpen}
              stepNumber={5}
              title="Novelty & Stability Detection"
              description="Evaluating the generated structures through our predicted property models to filter out unstable combinations, assigning a final novelty score before presentation via the dashboard."
              isLast={true}
            />
          </div>
        </section>

        {/* Technologies Used Section */}
        <section>
          <div className="flex items-center gap-4 mb-10">
            <div className="p-3 bg-indigo-500/10 rounded-xl border border-indigo-500/20">
              <Code2 className="w-6 h-6 text-indigo-400" />
            </div>
            <h2 className="text-3xl font-bold text-white">Technologies Used</h2>
          </div>

          <div className="bg-[#0b1121] border border-white/5 rounded-3xl p-8 shadow-inner">
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
              <TechBadge icon={Code2} name="Python" color="text-yellow-400" />
              <TechBadge icon={BrainCircuit} name="PyTorch" color="text-orange-500" />
              <TechBadge icon={Network} name="Scikit-learn" color="text-blue-400" />
              <TechBadge icon={Database} name="Pymatgen" color="text-emerald-400" />
              <TechBadge icon={Globe2} name="React" color="text-cyan-400" />
              <TechBadge icon={Server} name="Flask" color="text-gray-300" />
            </div>
          </div>
        </section>

      </div>
    </div>
  );
};

export default About;
