import React, { useMemo } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Sphere, Line, PerspectiveCamera, Text, Billboard } from '@react-three/drei';

const baseColorMap = {
  Fe: '#f59e0b', // orange
  O: '#ef4444',  // red
  Si: '#3b82f6', // blue
  C: '#9ca3af',  // gray
  N: '#22c55e',  // green
  K: '#a855f7',  // purple
  Na: '#f87171', // coral
  Li: '#38bdf8', // cyan
};

const hexToRgb = (hex) => {
  const clean = hex.replace('#', '');
  const bigint = parseInt(clean, 16);
  return {
    r: (bigint >> 16) & 255,
    g: (bigint >> 8) & 255,
    b: bigint & 255,
  };
};

const luminance = (hex) => {
  const { r, g, b } = hexToRgb(hex);
  return (0.299 * r + 0.587 * g + 0.114 * b) / 255;
};

const hashColor = (str) => {
  let hash = 0;
  for (let i = 0; i < str.length; i += 1) {
    hash = str.charCodeAt(i) + ((hash << 5) - hash);
  }
  const h = Math.abs(hash) % 360;
  return `hsl(${h}, 70%, 55%)`;
};

const getColorForElement = (element) => baseColorMap[element] || hashColor(element);

const seededRandom = (seed) => {
  let s = seed;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
};

const parseComposition = (formula) => {
  const regex = /([A-Z][a-z]?)(\d*)/g;
  const parts = [];
  let match;
  while ((match = regex.exec(formula)) !== null) {
    const element = match[1];
    const count = parseInt(match[2] || '1', 10);
    parts.push({ element, count });
  }
  return parts.length ? parts : [{ element: 'X', count: 1 }];
};

const generateAtoms = (formula) => {
  const parts = parseComposition(formula);
  const seed = [...formula].reduce((acc, ch) => acc + ch.charCodeAt(0), 0) || 1;
  const rand = seededRandom(seed);

  const atoms = [];
  parts.forEach(({ element, count }) => {
    for (let i = 0; i < count; i += 1) {
      atoms.push({
        element,
        x: (rand() - 0.5) * 4,
        y: (rand() - 0.5) * 4,
        z: (rand() - 0.5) * 4,
      });
    }
  });
  return atoms;
};

const generateBonds = (atoms) => {
  const bonds = [];
  for (let i = 0; i < atoms.length - 1; i += 1) {
    bonds.push([atoms[i], atoms[i + 1]]);
  }
  return bonds;
};

const Material3DViewer = ({ formula = 'Fe2O3' }) => {
  const atoms = useMemo(() => generateAtoms(formula), [formula]);
  const bonds = useMemo(() => generateBonds(atoms), [atoms]);
  const legend = useMemo(() => {
    const counts = atoms.reduce((acc, atom) => {
      acc[atom.element] = (acc[atom.element] || 0) + 1;
      return acc;
    }, {});
    return Object.entries(counts).map(([element, count]) => ({
      element,
      count,
      color: getColorForElement(element),
    }));
  }, [atoms]);

  return (
    <div className="w-full bg-[#0b1121] border border-white/10 rounded-2xl overflow-hidden backdrop-blur-xl shadow-[0_20px_60px_-30px_rgba(0,0,0,0.8)]">
      <div className="h-[400px]">
        <Canvas>
          <color attach="background" args={['#0b1121']} />
          <ambientLight intensity={0.5} />
          <directionalLight position={[5, 5, 5]} intensity={0.8} />
          <PerspectiveCamera makeDefault position={[6, 6, 6]} />
          <OrbitControls enableDamping />

          {bonds.map((pair, idx) => (
            <Line
              key={`bond-${idx}`}
              points={[
                [pair[0].x, pair[0].y, pair[0].z],
                [pair[1].x, pair[1].y, pair[1].z],
              ]}
              color="#6b7280"
              lineWidth={1}
              dashed={false}
            />
          ))}

          {atoms.map((atom, idx) => (
            <group key={`atom-${idx}`} position={[atom.x, atom.y, atom.z]}>
              <Sphere args={[0.2, 32, 32]}>
                <meshStandardMaterial
                  color={getColorForElement(atom.element)}
                  emissive={getColorForElement(atom.element)}
                  emissiveIntensity={0.2}
                  roughness={0.3}
                  metalness={0.2}
                />
              </Sphere>
              <Billboard follow>
                <Text
                  position={[0, 0, 0.3]}
                  fontSize={0.18}
                  color={luminance(getColorForElement(atom.element)) > 0.6 ? '#0b1121' : '#e5e7eb'}
                  anchorX="center"
                  anchorY="middle"
                  outlineWidth={0.02}
                  outlineColor={luminance(getColorForElement(atom.element)) > 0.6 ? '#0b1121' : '#f9fafb'}
                  depthTest={false}
                  renderOrder={10}
                >
                  {atom.element}
                </Text>
              </Billboard>
            </group>
          ))}
        </Canvas>
      </div>

      <div className="flex flex-wrap gap-3 px-4 py-3 border-t border-white/10 bg-white/5">
        {legend.map(({ element, count, color }) => (
          <div
            key={element}
            className="flex items-center gap-2 px-3 py-1 rounded-lg bg-white/5 border border-white/10 text-sm text-gray-200"
          >
            <span
              className="inline-block w-3 h-3 rounded-full"
              style={{ backgroundColor: color }}
            />
            <span className="font-mono">{element}</span>
            <span className="text-gray-400 text-xs">×{count}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Material3DViewer;
