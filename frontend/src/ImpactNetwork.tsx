import { useQuery } from '@tanstack/react-query'
import { GitBranch, ShieldAlert } from 'lucide-react'
import './impact-network.css'

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8001/api/v1'
type Node = { id: string; label: string; type: string; evidence: string; detail: string }
type Graph = { city: string; nodes: Node[]; edges: { source: string; target: string; relationship: string; evidence: string }[]; synthetic_data: boolean }

export function ImpactNetwork() {
  const graph = useQuery<Graph>({ queryKey: ['impact-network'], queryFn: async () => (await fetch(`${API_URL}/impact-network?city=Meerut`)).json() })
  return <div className="network-workspace"><div className="panel network-intro"><div><span className="eyebrow">PHASE 6 · GRAPH INTELLIGENCE</span><h2>Urban Disruption Impact Network</h2><p>Explore relationships grounded in stored incident, locality, department, and rainfall fields.</p></div><span className="demo-badge">{graph.data?.synthetic_data ? 'SYNTHETIC DATA' : 'MIXED DATA'}</span></div><div className="network-grid"><div className="panel network-canvas"><div className="panel-heading"><div><h2>Meerut relationship graph</h2><p>{graph.data?.nodes.length ?? 0} nodes · {graph.data?.edges.length ?? 0} relationships</p></div><GitBranch size={18} /></div><div className="network-nodes">{graph.data?.nodes.slice(0, 18).map((node) => <article className={`network-node ${node.type.toLowerCase().replaceAll(' ', '-')}`} key={node.id}><div><strong>{node.label}</strong><small>{node.type}</small></div><span>{node.evidence.replaceAll('_', ' ')}</span></article>)}</div></div><div className="panel evidence-panel"><div className="panel-heading"><div><h2>Evidence rules</h2><p>Interpretation guardrails</p></div><ShieldAlert size={18} /></div><div className="evidence-rule"><b>Verified observation</b><span>Stored incident or department fact.</span></div><div className="evidence-rule"><b>Geographic relationship</b><span>Derived from shared locality data.</span></div><div className="evidence-rule"><b>Potential impact</b><span>Hypothesis only; requires investigation.</span></div><p className="network-note">The graph does not prove road blockage, service disruption, or downstream impact.</p></div></div></div>
}
