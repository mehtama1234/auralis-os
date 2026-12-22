import { type PointerEvent, useMemo, useRef, useState } from 'react';
import { Badge, Button, ButtonRow, StatusTag } from '@mehtama1234/signal-desk-ui';
import type {
  PlatformOverview,
  ProductId,
  TraceabilityBundle,
} from '../lib/types';

interface EvidenceGraphWorkspaceProps {
  overview: PlatformOverview | null;
  traceability: TraceabilityBundle | null;
  onSelectProduct: (id: ProductId) => void;
  onSelectChapter: (slug: string) => void;
  onOpenTraceability: (target?: string) => void;
}

type NodeColumn = 'theme' | 'limit' | 'lab' | 'product';

interface GraphNode {
  id: string;
  column: NodeColumn;
  label: string;
  sublabel: string;
  x: number;
  y: number;
  traceTarget?: string;
  productId?: ProductId;
  chapterSlug?: string;
}

interface GraphEdge {
  id: string;
  from: string;
  to: string;
}

const FUNDAMENTAL_LIMITS: Array<{ id: string; label: string; desc: string }> = [
  { id: 'information', label: 'information', desc: 'Missing physical / spectral cues' },
  {
    id: 'waiting_or_movement',
    label: 'waiting_or_movement',
    desc: 'Latency, windowing & frame budgets',
  },
  {
    id: 'feedback_or_delay',
    label: 'feedback_or_delay',
    desc: 'Turn-taking & barge-in flush delay',
  },
  {
    id: 'sample_support',
    label: 'sample_support',
    desc: 'Worst-group & atypical speech coverage',
  },
  {
    id: 'boundary_constraint',
    label: 'boundary_constraint',
    desc: 'Channel & acoustic edge limits',
  },
  {
    id: 'incentive_or_proxy_gap',
    label: 'incentive_or_proxy_gap',
    desc: 'Clean-metric vs real-world proxy gap',
  },
];

const THEME_SLUGS: Array<{ num: string; slug: string; label: string }> = [
  { num: '01', slug: '01-sound-bodies-rooms', label: '01 Sound, Bodies & Rooms' },
  { num: '02', slug: '02-listening-through-noise', label: '02 Listening Through Noise' },
  { num: '03', slug: '03-sound-to-words', label: '03 Sound to Words' },
  { num: '04', slug: '04-meaning-and-turn-taking', label: '04 Meaning & Turn-Taking' },
  { num: '05', slug: '05-creating-controllable-speech', label: '05 Controllable Speech' },
  { num: '06', slug: '06-speakers-and-clinical-health', label: '06 Speakers & Clinical' },
  { num: '07', slug: '07-multilingual-accents-data', label: '07 Multilingual & Accents' },
  { num: '08', slug: '08-evidence-safety-deployment', label: '08 Evidence & Safety' },
];

const BASE_W = 1120;
const BASE_H = 560;

export function EvidenceGraphWorkspace({
  overview,
  traceability,
  onSelectProduct,
  onSelectChapter,
  onOpenTraceability,
}: EvidenceGraphWorkspaceProps) {
  const [zoom, setZoom] = useState<number>(1);
  const [pan, setPan] = useState<{ x: number; y: number }>({ x: 0, y: 0 });
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const dragRef = useRef<{ active: boolean; startX: number; startY: number; origX: number; origY: number }>({
    active: false,
    startX: 0,
    startY: 0,
    origX: 0,
    origY: 0,
  });

  const { nodes, edges } = useMemo(() => {
    const nodeList: GraphNode[] = [];
    const edgeList: GraphEdge[] = [];

    const labs = traceability ? Object.values(traceability.labs_by_id) : [];
    const sortedLabs = [...labs].sort((a, b) => a.lab_id.localeCompare(b.lab_id));
    const products = overview?.products ?? [];

    // Column 1: 8 Themes
    THEME_SLUGS.forEach((t, idx) => {
      nodeList.push({
        id: `theme:${t.num}`,
        column: 'theme',
        label: t.label,
        sublabel: 'Deep Survey + MML',
        x: 30,
        y: 52 + idx * 62,
        traceTarget: t.slug,
        chapterSlug: t.slug,
      });
    });

    // Column 2: 6 Fundamental Limits
    FUNDAMENTAL_LIMITS.forEach((lim, idx) => {
      nodeList.push({
        id: `limit:${lim.id}`,
        column: 'limit',
        label: lim.label,
        sublabel: lim.desc,
        x: 315,
        y: 78 + idx * 78,
      });
    });

    // Column 3: 8 Labs
    sortedLabs.forEach((lab, idx) => {
      const numMatch = lab.lab_id.match(/lab(\d{2})/);
      const num = numMatch ? numMatch[1] : `0${idx + 1}`;
      nodeList.push({
        id: `lab:${lab.lab_id}`,
        column: 'lab',
        label: lab.lab_id,
        sublabel: lab.topic.slice(0, 32),
        x: 610,
        y: 52 + idx * 62,
        traceTarget: lab.lab_id,
        chapterSlug: THEME_SLUGS[idx]?.slug,
      });

      const limitId = `limit:${lab.fundamental_limit}`;
      edgeList.push({
        id: `e:theme:${num}->${limitId}`,
        from: `theme:${num}`,
        to: limitId,
      });
      edgeList.push({
        id: `e:${limitId}->lab:${lab.lab_id}`,
        from: limitId,
        to: `lab:${lab.lab_id}`,
      });
    });

    // Column 4: 5 Product North Stars
    products.forEach((prod, idx) => {
      nodeList.push({
        id: `product:${prod.id}`,
        column: 'product',
        label: prod.name,
        sublabel: prod.title.slice(0, 32),
        x: 890,
        y: 88 + idx * 92,
        traceTarget: prod.mml_packets[0] ?? prod.lab_ids[0],
        productId: prod.id,
      });

      for (const labId of prod.lab_ids) {
        edgeList.push({
          id: `e:lab:${labId}->product:${prod.id}`,
          from: `lab:${labId}`,
          to: `product:${prod.id}`,
        });
      }
    });

    return { nodes: nodeList, edges: edgeList };
  }, [overview, traceability]);

  const nodeMap = useMemo(() => {
    const map = new Map<string, GraphNode>();
    for (const n of nodes) map.set(n.id, n);
    return map;
  }, [nodes]);

  // Compute full upstream + downstream chain for selected node
  const highlightedIds = useMemo(() => {
    if (!selectedNodeId) return null;
    const related = new Set<string>([selectedNodeId]);

    // Walk downstream
    const downQueue = [selectedNodeId];
    while (downQueue.length > 0) {
      const curr = downQueue.shift()!;
      for (const e of edges) {
        if (e.from === curr && !related.has(e.to)) {
          related.add(e.to);
          downQueue.push(e.to);
        }
      }
    }

    // Walk upstream
    const upQueue = [selectedNodeId];
    while (upQueue.length > 0) {
      const curr = upQueue.shift()!;
      for (const e of edges) {
        if (e.to === curr && !related.has(e.from)) {
          related.add(e.from);
          upQueue.push(e.from);
        }
      }
    }

    return related;
  }, [selectedNodeId, edges]);

  const selectedNode = selectedNodeId ? nodeMap.get(selectedNodeId) ?? null : null;

  const handleZoomIn = () => setZoom((z) => Math.min(2.0, Number((z + 0.25).toFixed(2))));
  const handleZoomOut = () => setZoom((z) => Math.max(0.6, Number((z - 0.25).toFixed(2))));
  const handleReset = () => {
    setZoom(1);
    setPan({ x: 0, y: 0 });
    setSelectedNodeId(null);
  };

  const handlePointerDown = (e: PointerEvent<SVGSVGElement>) => {
    if ((e.target as HTMLElement).closest('[data-graph-node="true"]')) return;
    dragRef.current = {
      active: true,
      startX: e.clientX,
      startY: e.clientY,
      origX: pan.x,
      origY: pan.y,
    };
  };

  const handlePointerMove = (e: PointerEvent<SVGSVGElement>) => {
    if (!dragRef.current.active) return;
    const dx = (e.clientX - dragRef.current.startX) / zoom;
    const dy = (e.clientY - dragRef.current.startY) / zoom;
    setPan({
      x: dragRef.current.origX - dx,
      y: dragRef.current.origY - dy,
    });
  };

  const handlePointerUp = () => {
    dragRef.current.active = false;
  };

  const vbW = BASE_W / zoom;
  const vbH = BASE_H / zoom;
  const vbX = pan.x + (BASE_W - vbW) / 2;
  const vbY = pan.y + (BASE_H - vbH) / 2;
  const viewBox = `${vbX.toFixed(1)} ${vbY.toFixed(1)} ${vbW.toFixed(1)} ${vbH.toFixed(1)}`;

  return (
    <div className="auralis-workspace">
      <div className="auralis-workspace-head">
        <div>
          <h2 className="auralis-workspace-title">Evidence Traceability Graph</h2>
          <p className="auralis-workspace-dek">
            Interactive dependency map connecting 8 Research Themes → 6 Fundamental Limits →
            8 Zero-GPU Verification Labs → 5 Product North Stars. Click any node to trace its
            full causal chain.
          </p>
        </div>
        <div className="auralis-meta-row">
          <StatusTag kind="reading">Zoom: {Math.round(zoom * 100)}%</StatusTag>
          <ButtonRow>
            <Button variant="secondary" size="sm" onClick={handleZoomIn}>
              Zoom In
            </Button>
            <Button variant="secondary" size="sm" onClick={handleZoomOut}>
              Zoom Out
            </Button>
            <Button variant="quiet" size="sm" onClick={handleReset}>
              Reset View
            </Button>
          </ButtonRow>
        </div>
      </div>

      <div className="auralis-panel">
        <div className="auralis-graph-frame">
          <svg
            className="auralis-graph-svg"
            viewBox={viewBox}
            role="img"
            aria-label="Auralis OS Evidence Graph connecting 8 Themes, 6 Fundamental Limits, 8 Labs, and 5 Products"
            onPointerDown={handlePointerDown}
            onPointerMove={handlePointerMove}
            onPointerUp={handlePointerUp}
            onPointerLeave={handlePointerUp}
          >
            {/* Column headers */}
            <text x="30" y="26" className="auralis-graph-colhead">
              8 RESEARCH THEMES
            </text>
            <text x="315" y="26" className="auralis-graph-colhead">
              6 FUNDAMENTAL LIMITS
            </text>
            <text x="610" y="26" className="auralis-graph-colhead">
              8 ZERO-GPU LABS
            </text>
            <text x="890" y="26" className="auralis-graph-colhead">
              5 PRODUCT NORTH STARS
            </text>

            {/* Edges */}
            {edges.map((edge) => {
              const fromNode = nodeMap.get(edge.from);
              const toNode = nodeMap.get(edge.to);
              if (!fromNode || !toNode) return null;
              const x1 = fromNode.x + 210;
              const y1 = fromNode.y + 22;
              const x2 = toNode.x;
              const y2 = toNode.y + 22;
              const midX = (x1 + x2) / 2;
              const isRelated =
                !highlightedIds ||
                (highlightedIds.has(edge.from) && highlightedIds.has(edge.to));
              return (
                <path
                  key={edge.id}
                  d={`M ${x1} ${y1} C ${midX} ${y1}, ${midX} ${y2}, ${x2} ${y2}`}
                  className="auralis-graph-edge"
                  data-state={
                    highlightedIds ? (isRelated ? 'active' : 'dimmed') : 'default'
                  }
                />
              );
            })}

            {/* Nodes */}
            {nodes.map((node) => {
              const isSelected = node.id === selectedNodeId;
              const state = !highlightedIds
                ? 'default'
                : isSelected
                  ? 'selected'
                  : highlightedIds.has(node.id)
                    ? 'related'
                    : 'dimmed';
              return (
                <g
                  key={node.id}
                  data-graph-node="true"
                  data-column={node.column}
                  data-state={state}
                  className="auralis-graph-node"
                  role="button"
                  tabIndex={0}
                  aria-label={`${node.column}: ${node.label}`}
                  onClick={() =>
                    setSelectedNodeId((prev) => (prev === node.id ? null : node.id))
                  }
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      setSelectedNodeId((prev) => (prev === node.id ? null : node.id));
                    }
                  }}
                >
                  <rect
                    x={node.x}
                    y={node.y}
                    width="210"
                    height="44"
                    rx="6"
                    className="auralis-graph-node-rect"
                  />
                  <text
                    x={node.x + 10}
                    y={node.y + 18}
                    className="auralis-graph-node-title"
                  >
                    {node.label.slice(0, 26)}
                  </text>
                  <text
                    x={node.x + 10}
                    y={node.y + 34}
                    className="auralis-graph-node-sub"
                  >
                    {node.sublabel.slice(0, 30)}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>

        <p className="auralis-muted">
          Drag empty canvas to pan · Click any node to highlight its full upstream &amp;
          downstream chain.
        </p>
      </div>

      {/* Selected Node Inspector */}
      <div className="auralis-panel">
        {selectedNode ? (
          <div className="auralis-stack">
            <div className="auralis-workspace-head">
              <div>
                <p className="auralis-section-label">Selected Evidence Node</p>
                <h3 className="auralis-panel-title">{selectedNode.label}</h3>
                <p className="auralis-muted">{selectedNode.sublabel}</p>
              </div>
              <div className="auralis-meta-row">
                <Badge kind="current">{selectedNode.column.toUpperCase()}</Badge>
                <Badge kind="count">
                  {highlightedIds ? highlightedIds.size : 1} nodes in chain
                </Badge>
              </div>
            </div>

            <ButtonRow>
              <Button
                variant="primary"
                onClick={() => onOpenTraceability(selectedNode.traceTarget)}
              >
                Open Traceability Drawer
              </Button>
              {selectedNode.chapterSlug ? (
                <Button
                  variant="secondary"
                  onClick={() => onSelectChapter(selectedNode.chapterSlug!)}
                >
                  Read Deep Survey Chapter
                </Button>
              ) : null}
              {selectedNode.productId ? (
                <Button
                  variant="secondary"
                  onClick={() => onSelectProduct(selectedNode.productId!)}
                >
                  Open {selectedNode.label} Workspace
                </Button>
              ) : null}
            </ButtonRow>
          </div>
        ) : (
          <div className="auralis-meta-row">
            <p className="auralis-muted">
              Select any Theme, Fundamental Limit, Lab, or Product node above to inspect its
              full traceability chain and open the Why-Ladder drawer.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
