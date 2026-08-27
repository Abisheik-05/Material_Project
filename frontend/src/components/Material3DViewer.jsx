import React from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Sphere, PerspectiveCamera, Text, Billboard, Line } from '@react-three/drei';
import * as THREE from 'three';
import { materialService } from '../services/api';

const baseColorMap = {
  Fe: '#f59e0b',
  O: '#ef4444',
  Si: '#3b82f6',
  C: '#9ca3af',
  N: '#22c55e',
  K: '#a855f7',
  Na: '#f87171',
  Li: '#38bdf8',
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

const atomicRadius = {
  H: 0.25, C: 0.7, N: 0.65, O: 0.6, Na: 1.8, K: 2.2, Si: 1.1, Fe: 1.2,
};

const RotatingGroup = ({ children }) => {
  const groupRef = React.useRef(null);

  useFrame((_, delta) => {
    if (!groupRef.current) return;
    groupRef.current.rotation.y += delta * 0.08;
  });

  return <group ref={groupRef}>{children}</group>;
};

const BondCylinder = ({ start, end, color = '#f8fafc', radius = 0.15, opacity = 1.0 }) => {
  const { midpoint, quat, length } = React.useMemo(() => {
    const s = new THREE.Vector3(start[0], start[1], start[2]);
    const e = new THREE.Vector3(end[0], end[1], end[2]);
    const d = e.clone().sub(s);
    const l = d.length();
    const m = s.clone().add(e).multiplyScalar(0.5);
    const q = new THREE.Quaternion();
    if (l > 0) {
      q.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
    }
    return { midpoint: m, quat: q, length: l };
  }, [start, end]);

  if (!length) return null;

  return (
    <mesh
      position={[midpoint.x, midpoint.y, midpoint.z]}
      quaternion={[quat.x, quat.y, quat.z, quat.w]}
      castShadow
      receiveShadow
    >
      <cylinderGeometry args={[radius, radius, length, 10]} />
      <meshStandardMaterial
        color={color}
        emissive="#dbe4ee"
        emissiveIntensity={0.16}
        roughness={0.08}
        metalness={0.92}
        transparent
        opacity={opacity}
      />
    </mesh>
  );
};

const UnitCell = ({ lattice }) => {
  if (!lattice) return null;
  const [a, b, c] = lattice;
  const v0 = new THREE.Vector3(0, 0, 0);
  const v1 = new THREE.Vector3(...a);
  const v2 = new THREE.Vector3(...b);
  const v3 = new THREE.Vector3().addVectors(v1, v2);
  const v4 = new THREE.Vector3(...c);
  const v5 = new THREE.Vector3().addVectors(v1, v4);
  const v6 = new THREE.Vector3().addVectors(v2, v4);
  const v7 = new THREE.Vector3().addVectors(v1, v2).add(v4);

  const edges = [
    [v0, v1], [v0, v2], [v0, v4],
    [v1, v3], [v1, v5],
    [v2, v3], [v2, v6],
    [v4, v5], [v4, v6],
    [v3, v7], [v5, v7], [v6, v7],
  ];

  return edges.map(([p1, p2], idx) => (
    <Line
      key={`cell-edge-${idx}`}
      points={[
        [p1.x, p1.y, p1.z],
        [p2.x, p2.y, p2.z],
      ]}
      color="#334155"
      lineWidth={1}
      transparent
      opacity={0.25}
    />
  ));
};

const getCameraPosition = (bbox) => {
  if (!bbox?.min || !bbox?.max) {
    return [8, 8, 8];
  }

  const dx = bbox.max.x - bbox.min.x;
  const dy = bbox.max.y - bbox.min.y;
  const dz = bbox.max.z - bbox.min.z;
  const maxSpan = Math.max(dx, dy, dz, 1);
  const distance = Math.max(8, maxSpan * 1.8);

  return [distance, distance * 0.85, distance];
};

const Material3DViewer = ({ formula = 'Fe2O3' }) => {
  const [atoms, setAtoms] = React.useState([]);
  const [apiBonds, setApiBonds] = React.useState([]);
  const [lattice, setLattice] = React.useState(null);
  const [bbox, setBbox] = React.useState(null);
  const [source, setSource] = React.useState('');
  const [isReal, setIsReal] = React.useState(false);
  const [usedFormula, setUsedFormula] = React.useState('');
  const [error, setError] = React.useState('');
  const [hovered, setHovered] = React.useState(null);

  React.useEffect(() => {
    let isMounted = true;
    const fetchStructure = async () => {
      setError('');
      try {
        const data = await materialService.getMaterialStructure(formula);
        if (isMounted) {
          setAtoms(data.atoms || []);
          setApiBonds(data.bonds || []);
          setLattice(data.lattice || null);
          setBbox(data.bbox || null);
          setSource(data.source || '');
          setIsReal(Boolean(data.is_real));
          setUsedFormula(data.used_formula || formula);
        }
      } catch (err) {
        if (isMounted) {
          setError(err.message || 'Failed to load structure');
          setAtoms([]);
          setApiBonds([]);
          setLattice(null);
          setBbox(null);
          setSource('');
          setIsReal(false);
          setUsedFormula(formula);
        }
      }
    };
    fetchStructure();
    return () => { isMounted = false; };
  }, [formula]);

  const displayAtoms = React.useMemo(() => {
    const compactFactor = 0.88;
    return atoms.map((a) => ({
      ...a,
      x: a.x * compactFactor,
      y: a.y * compactFactor,
      z: a.z * compactFactor,
    }));
  }, [atoms]);

  const bonds = React.useMemo(() => {
    if (!displayAtoms.length) return [];
    // For very large structures, skip bonds to avoid clutter/perf issues
    if (displayAtoms.length > 120) return [];

    // Prefer scientifically extracted bonds from backend when available.
    if (apiBonds.length) {
      return apiBonds
        .filter((b) => Number.isInteger(b.a) && Number.isInteger(b.b))
        .filter((b) => b.a >= 0 && b.b >= 0 && b.a < displayAtoms.length && b.b < displayAtoms.length)
        .map((b) => ({
          key: `${b.a}-${b.b}`,
          a: displayAtoms[b.a],
          b: displayAtoms[b.b],
        }));
    }

    const neighborsPerAtom = 2;
    const edges = new Map();

    for (let i = 0; i < displayAtoms.length; i += 1) {
      const dists = [];
      for (let j = 0; j < displayAtoms.length; j += 1) {
        if (i === j) continue;
        const dx = displayAtoms[i].x - displayAtoms[j].x;
        const dy = displayAtoms[i].y - displayAtoms[j].y;
        const dz = displayAtoms[i].z - displayAtoms[j].z;
        const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
        dists.push({ j, dist });
      }

      dists.sort((a, b) => a.dist - b.dist);
      const nearest = dists.slice(0, neighborsPerAtom);
      for (const n of nearest) {
        const a = Math.min(i, n.j);
        const b = Math.max(i, n.j);
        const key = `${a}-${b}`;
        if (!edges.has(key)) {
          edges.set(key, {
            key,
            a: displayAtoms[a],
            b: displayAtoms[b],
          });
        }
      }
    }

    return Array.from(edges.values());
  }, [displayAtoms, apiBonds]);

  const legend = React.useMemo(() => {
    const counts = displayAtoms.reduce((acc, atom) => {
      acc[atom.element] = (acc[atom.element] || 0) + 1;
      return acc;
    }, {});
    return Object.entries(counts).map(([element, count]) => ({
      element,
      count,
      color: getColorForElement(element),
    }));
  }, [displayAtoms]);

  const cameraPosition = React.useMemo(() => getCameraPosition(bbox), [bbox]);

  return (
    <div className="w-full bg-[#0b1121] border border-white/10 rounded-2xl overflow-hidden backdrop-blur-xl shadow-[0_20px_60px_-30px_rgba(0,0,0,0.8)]">
      <div className="h-[400px]">
        <Canvas
          shadows="basic"
          gl={{
            antialias: true,
          }}
          onCreated={({ gl }) => {
            gl.shadowMap.enabled = true;
            gl.shadowMap.type = THREE.PCFShadowMap;
          }}
        >
          <color attach="background" args={['#0b1121']} />
          <ambientLight intensity={0.62} />
          <directionalLight
            position={[5, 6, 4]}
            intensity={1.0}
            castShadow
            shadow-mapSize-width={1024}
            shadow-mapSize-height={1024}
          />
          <pointLight position={[-3, 2, 4]} intensity={0.6} color="#c7d2fe" />
          <PerspectiveCamera makeDefault position={cameraPosition} />
          <OrbitControls enableDamping target={[0, 0, 0]} />

          <RotatingGroup>
          <UnitCell lattice={lattice} />
          {bonds.map((bond) => (
            <BondCylinder
              key={bond.key}
              start={[bond.a.x, bond.a.y, bond.a.z]}
              end={[bond.b.x, bond.b.y, bond.b.z]}
              color="#f8fafc"
              radius={0.15}
              opacity={1.0}
            />
          ))}

          {displayAtoms.map((atom, idx) => {
            const r = atomicRadius[atom.element] || 1;
            // Keep element scaling, but enforce a minimum visual size
            // so lighter/smaller elements do not become too tiny to read.
            const visualRadius = Math.max(1.4, r);
            const sphereRadius = 0.46 * visualRadius;
            const labelOffset = sphereRadius * 1.25;
            return (
              <group
                key={`atom-${idx}`}
                position={[atom.x, atom.y, atom.z]}
                onPointerOver={() => setHovered(idx)}
                onPointerOut={() => setHovered((h) => (h === idx ? null : h))}
              >
              <Sphere args={[sphereRadius, 32, 32]}>
                <meshStandardMaterial
                  color={getColorForElement(atom.element)}
                  emissive={getColorForElement(atom.element)}
                  emissiveIntensity={0.32}
                  roughness={0.25}
                  metalness={0.1}
                  flatShading={false}
                />
              </Sphere>
              <Billboard follow>
                <Text
                  position={[0, 0, labelOffset]}
                  fontSize={0.48}
                  color="#f8fafc"
                  anchorX="center"
                  anchorY="middle"
                  fontWeight="800"
                  outlineWidth={0.08}
                  outlineColor="#000000"
                  depthTest={false}  // always visible even when overlapping
                  renderOrder={20}
                >
                  {atom.element}
                </Text>
              </Billboard>
            </group>
            );
          })}
          </RotatingGroup>
        </Canvas>
      </div>

      <div className="flex flex-wrap gap-3 px-4 py-3 border-t border-white/10 bg-white/5">
        {source && (
          <span className="text-xs px-2 py-1 rounded-full border border-white/15 bg-white/5 text-gray-300">
            {isReal
              ? `Materials Project structure (${usedFormula || formula})`
              : `Closest known material shown (${usedFormula || formula})`}
          </span>
        )}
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
        {error && <span className="text-xs text-red-400">{error}</span>}
        {!displayAtoms.length && !error && (
          <span className="text-xs text-gray-400">No structure data available.</span>
        )}
      </div>
    </div>
  );
};

export default Material3DViewer;
