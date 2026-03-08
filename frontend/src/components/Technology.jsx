import React from 'react';
import { Terminal, Network, Hexagon, BarChart3 } from 'lucide-react';

const technologies = [
  {
    icon: <Terminal className="w-6 h-6" />,
    name: "Python Ecosystem",
    description: "Built on robust Python libraries including PyTorch, NumPy, and Pandas for high-performance computing.",
    color: "from-blue-400 to-blue-600"
  },
  {
    icon: <Network className="w-6 h-6" />,
    name: "AI & Machine Learning",
    description: "State-of-the-art Generative Adversarial Networks (GANs) and Graph Neural Networks (GNNs) for materials.",
    color: "from-emerald-400 to-emerald-600"
  },
  {
    icon: <Hexagon className="w-6 h-6" />,
    name: "Materials Science",
    description: "Integration with Materials Project API and advanced DFT (Density Functional Theory) simulators.",
    color: "from-indigo-400 to-indigo-600"
  },
  {
    icon: <BarChart3 className="w-6 h-6" />,
    name: "Data Analysis",
    description: "High-throughput screening pipelines and exploratory data analysis of massive chemical spaces.",
    color: "from-teal-400 to-teal-600"
  }
];

const Technology = () => {
  return (
    <section className="py-24 bg-gradient-to-b from-transparent to-[#0a0f1b] border-t border-white/5">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col md:flex-row gap-12 items-center">
          {/* Text Content */}
          <div className="md:w-1/3">
            <h2 className="text-3xl font-bold mb-6 text-white">
              Powered by Advanced Tech
            </h2>
            <p className="text-gray-400 leading-relaxed mb-8">
              MaterialAI leverages cutting-edge technology stacks to bridge the gap between computer science and physical chemistry, providing unparalleled accuracy in predictions.
            </p>
            <button className="text-sm font-semibold text-blue-400 hover:text-blue-300 flex items-center gap-2 transition-colors">
              Read our whitepaper <span className="text-lg">→</span>
            </button>
          </div>

          {/* Tech Grid */}
          <div className="md:w-2/3 grid grid-cols-1 sm:grid-cols-2 gap-4">
            {technologies.map((tech, index) => (
              <div 
                key={index}
                className="bg-[#151e32]/80 backdrop-blur-md rounded-xl p-6 border border-white/5 hover:border-white/10 hover:-translate-y-1 transition-all duration-300"
              >
                <div className={`w-12 h-12 rounded-lg bg-gradient-to-br ${tech.color} flex items-center justify-center text-white mb-4 shadow-lg`}>
                  {tech.icon}
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">{tech.name}</h3>
                <p className="text-sm text-gray-500 leading-relaxed">
                  {tech.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
};

export default Technology;
