import { useCallback, useEffect } from 'react';
import {
  ReactFlow,
  useNodesState,
  useEdgesState,
  Background,
  Controls,
  Handle,
  Position,
  MarkerType,
  BaseEdge,
  getBezierPath,
  BackgroundVariant
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import dagre from 'dagre';
import { FileText, Search, Zap } from 'lucide-react';

interface CitationGraphProps {
  sources: { filename: string; score: number }[];
}

const dagreGraph = new dagre.graphlib.Graph();
dagreGraph.setDefaultEdgeLabel(() => ({}));

// Increase dimensions for more spacious layout
const nodeWidth = 280;
const nodeHeight = 100;

const getLayoutedElements = (nodes: any[], edges: any[], direction = 'TB') => {
  dagreGraph.setGraph({ rankdir: direction, ranksep: 100, nodesep: 40 });

  nodes.forEach((node) => {
    dagreGraph.setNode(node.id, { width: nodeWidth, height: nodeHeight });
  });

  edges.forEach((edge) => {
    dagreGraph.setEdge(edge.source, edge.target);
  });

  dagre.layout(dagreGraph);

  const newNodes = nodes.map((node) => {
    const nodeWithPosition = dagreGraph.node(node.id);
    return {
      ...node,
      targetPosition: 'top',
      sourcePosition: 'bottom',
      position: {
        x: nodeWithPosition.x - nodeWidth / 2,
        y: nodeWithPosition.y - nodeHeight / 2,
      },
    };
  });

  return { nodes: newNodes, edges };
};

// --- Custom Edge Component ---
const AnimatedParticleEdge = ({
  id,
  sourceX,
  sourceY,
  targetX,
  targetY,
  sourcePosition,
  targetPosition,
  style = {},
  markerEnd,
}: any) => {
  const [edgePath] = getBezierPath({
    sourceX,
    sourceY,
    sourcePosition,
    targetX,
    targetY,
    targetPosition,
  });

  return (
    <>
      <svg style={{ position: 'absolute', width: 0, height: 0 }}>
        <defs>
          <linearGradient id={`gradient-${id}`} x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stopColor="#C8A165" stopOpacity={0.1} />
            <stop offset="100%" stopColor="#C8A165" stopOpacity={0.8} />
          </linearGradient>
        </defs>
      </svg>
      <BaseEdge
        path={edgePath}
        markerEnd={markerEnd}
        style={{
          ...style,
          stroke: `url(#gradient-${id})`,
          strokeWidth: 2,
        }}
        className="react-flow__edge-path"
      />
      {/* Glowing animated particle flowing along the bezier curve */}
      <circle r="4" fill="#C8A165" filter="drop-shadow(0 0 4px #C8A165)">
        <animateMotion dur="2.5s" repeatCount="indefinite" path={edgePath} />
      </circle>
    </>
  );
};

// --- Custom Node Component ---
const GlassmorphismNode = ({ data }: any) => {
  const isQuery = data.isQuery;
  const scorePercent = data.score !== undefined ? data.score * 100 : 0;
  
  return (
    <div className={`
      relative group px-4 py-4 rounded-xl shadow-2xl border backdrop-blur-md min-w-[260px] max-w-[300px]
      transition-all duration-300 hover:-translate-y-1 hover:shadow-firmiq-accent/10
      ${isQuery 
        ? 'bg-black/40 border-firmiq-accent/30 shadow-[0_0_25px_rgba(200,161,101,0.15)]' 
        : 'bg-firmiq-surface/90 border-firmiq-border hover:border-firmiq-accent/40'}
    `}>
      {/* Background glow pulse for query node */}
      {isQuery && (
        <div className="absolute inset-0 rounded-xl bg-firmiq-accent/10 blur-xl -z-10 animate-pulse" />
      )}
      
      <div className="flex items-start gap-4">
        {/* Icon container */}
        <div className={`
          p-3 rounded-lg flex items-center justify-center flex-shrink-0
          ${isQuery 
            ? 'bg-gradient-to-br from-firmiq-accent/30 to-firmiq-accent/5 text-firmiq-accent border border-firmiq-accent/20' 
            : 'bg-firmiq-surface-light text-firmiq-text-secondary border border-firmiq-border'}
        `}>
          {isQuery ? <Search className="w-5 h-5" /> : <FileText className="w-5 h-5" />}
        </div>
        
        {/* Text Content */}
        <div className="flex-1 min-w-0 flex flex-col justify-center pt-0.5">
          <div className="text-sm font-semibold text-firmiq-text-primary truncate" title={data.label}>
            {data.label}
          </div>
          
          {isQuery && (
            <div className="flex items-center gap-1.5 mt-1 text-[10px] text-firmiq-accent uppercase tracking-wider font-medium">
              <Zap className="w-3 h-3 fill-firmiq-accent" /> Active Trace
            </div>
          )}

          {!isQuery && data.score !== undefined && (
            <div className="mt-2.5">
              <div className="flex justify-between items-end mb-1.5">
                <span className="text-[10px] text-firmiq-muted uppercase tracking-wider font-medium">Relevance</span>
                <span className="text-xs text-firmiq-accent font-mono font-bold leading-none">{scorePercent.toFixed(0)}%</span>
              </div>
              <div className="h-1.5 w-full bg-black/40 rounded-full overflow-hidden shadow-inner">
                <div 
                  className="h-full bg-gradient-to-r from-firmiq-accent/40 to-firmiq-accent rounded-full relative"
                  style={{ width: `${Math.min(scorePercent, 100)}%` }}
                >
                  {/* Sheen effect on progress bar */}
                  <div className="absolute inset-0 bg-white/20 w-1/2 -skew-x-12 translate-x-[-100%] group-hover:animate-[shimmer_1.5s_infinite]" />
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
      
      {/* Sleek Handles */}
      <Handle type="target" position={Position.Top} className="!w-3 !h-3 !bg-firmiq-background !border-2 !border-firmiq-accent/60 !rounded-md" />
      <Handle type="source" position={Position.Bottom} className="!w-3 !h-3 !bg-firmiq-background !border-2 !border-firmiq-accent/60 !rounded-md" />
    </div>
  );
};

const nodeTypes = { custom: GlassmorphismNode };
const edgeTypes = { animatedParticle: AnimatedParticleEdge };

export default function CitationGraph({ sources }: CitationGraphProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState<any>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<any>([]);

  useEffect(() => {
    if (!sources || sources.length === 0) return;

    // Deduplicate sources by filename and keep highest score
    const uniqueSourcesMap = new Map<string, number>();
    sources.forEach(src => {
      const currentScore = uniqueSourcesMap.get(src.filename) || 0;
      if (src.score > currentScore) {
        uniqueSourcesMap.set(src.filename, src.score);
      }
    });
    
    const uniqueSources = Array.from(uniqueSourcesMap.entries()).map(([filename, score]) => ({ filename, score }));

    const initialNodes: any[] = [
      {
        id: 'query',
        type: 'custom',
        data: { label: 'User Query', isQuery: true },
        position: { x: 0, y: 0 },
      },
    ];

    const initialEdges: any[] = [];

    uniqueSources.forEach((source, index) => {
      const nodeId = `doc-${index}`;
      initialNodes.push({
        id: nodeId,
        type: 'custom',
        data: { label: source.filename, isQuery: false, score: source.score },
        position: { x: 0, y: 0 },
      });

      initialEdges.push({
        id: `e-query-${nodeId}`,
        source: 'query',
        target: nodeId,
        type: 'animatedParticle',
        animated: true,
        markerEnd: {
          type: MarkerType.ArrowClosed,
          color: '#C8A165',
          width: 20,
          height: 20,
        },
      });
    });

    const { nodes: layoutedNodes, edges: layoutedEdges } = getLayoutedElements(
      initialNodes,
      initialEdges
    );

    setNodes(layoutedNodes);
    setEdges(layoutedEdges);
  }, [sources, setNodes, setEdges]);

  return (
    <div className="h-[380px] w-full rounded-xl border border-firmiq-border/60 shadow-[inset_0_2px_20px_rgba(0,0,0,0.2)] overflow-hidden mt-6 relative bg-gradient-to-b from-[#0a0a0a] to-[#111]">
      <div className="absolute top-0 inset-x-0 z-10 p-4 bg-gradient-to-b from-black/80 to-transparent pointer-events-none flex items-center justify-between">
        <div>
          <h3 className="text-sm font-bold text-firmiq-accent flex items-center gap-2">
            <Zap className="w-4 h-4" /> Citation Graph
          </h3>
          <span className="text-xs text-firmiq-text-secondary mt-0.5 block">Knowledge Retrieval Trace</span>
        </div>
      </div>
      
      <div className="h-full w-full">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          nodeTypes={nodeTypes}
          edgeTypes={edgeTypes}
          fitView
          fitViewOptions={{ padding: 0.3 }}
          attributionPosition="bottom-right"
          minZoom={0.5}
          maxZoom={1.5}
          className="[&_.react-flow__attribution]:!opacity-30"
        >
          {/* Subtle dot background matching the dark theme */}
          <Background 
            variant={BackgroundVariant.Dots} 
            gap={24} 
            size={1.5} 
            color="#C8A165" 
            style={{ opacity: 0.15 }} 
          />
          <Controls className="!bg-firmiq-surface !border-firmiq-border !fill-firmiq-text-primary !rounded-lg overflow-hidden shadow-lg" />
        </ReactFlow>
      </div>
      
      {/* Required for custom shimmer animation in Tailwind and React Flow overrides */}
      <style>{`
        @keyframes shimmer {
          100% {
            transform: translateX(100%) skewX(-12deg);
          }
        }
        
        /* Dark Theme Overrides for React Flow Controls */
        .react-flow__controls {
          background-color: #1a1a1a !important;
          border: 1px solid rgba(255, 255, 255, 0.1) !important;
          border-radius: 8px !important;
          overflow: hidden !important;
          box-shadow: 0 4px 12px rgba(0,0,0,0.5) !important;
        }
        .react-flow__controls-button {
          background-color: #1a1a1a !important;
          border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
          fill: #C8A165 !important;
          transition: background-color 0.2s !important;
        }
        .react-flow__controls-button:hover {
          background-color: #2a2a2a !important;
        }
        .react-flow__controls-button:last-child {
          border-bottom: none !important;
        }
        .react-flow__attribution {
          background: transparent !important;
          color: rgba(255, 255, 255, 0.2) !important;
        }
        .react-flow__attribution a {
          color: rgba(255, 255, 255, 0.2) !important;
        }
      `}</style>
    </div>
  );
}
