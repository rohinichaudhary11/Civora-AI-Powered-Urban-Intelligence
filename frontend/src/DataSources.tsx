import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { CheckCircle2, ExternalLink, RefreshCw, WifiOff } from 'lucide-react'
import './data-sources.css'

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8001/api/v1'
type Source = { key: string; name: string; category: string; status: string; integration_method: string; source_url?: string; attribution?: string; record_count: number; freshness: string; is_synthetic: boolean }

export function DataSources() {
  const client = useQueryClient()
  const sources = useQuery<Source[]>({ queryKey: ['data-sources'], queryFn: async () => (await fetch(`${API_URL}/data-sources`)).json() })
  const test = useMutation({ mutationFn: async (key: string) => { const response = await fetch(`${API_URL}/data-sources/${key}/test`, { method: 'POST' }); if (!response.ok) throw new Error('Test failed'); return response.json() }, onSuccess: () => client.invalidateQueries({ queryKey: ['data-sources'] }) })
  return <div className="source-registry"><div className="panel source-intro"><div><span className="eyebrow">PHASE 4 FOUNDATION</span><h2>Data source registry</h2><p>Every source has an explicit state. Unconfigured connectors are shown as unavailable until credentials and an integration path are verified.</p></div><span className="ready-tag">{sources.data?.length ?? 0} SOURCES</span></div><div className="source-grid">{sources.data?.map((source) => <article className="panel source-card" key={source.key}><div className="source-card-head"><div className="source-icon">{source.status === 'Unavailable' ? <WifiOff size={18} /> : <CheckCircle2 size={18} />}</div><div><h3>{source.name}</h3><span>{source.category}</span></div><span className={`source-status ${source.status.toLowerCase().replaceAll(' ', '-')}`}>{source.status}</span></div><dl><div><dt>Integration</dt><dd>{source.integration_method}</dd></div><div><dt>Records</dt><dd>{source.record_count.toLocaleString()}</dd></div><div><dt>Freshness</dt><dd>{source.freshness}</dd></div></dl><p className="source-attribution">{source.attribution ?? 'No attribution configured.'}</p><div className="source-actions"><button className="secondary-btn" onClick={() => test.mutate(source.key)} disabled={test.isPending}><RefreshCw size={14} /> Test availability</button>{source.source_url && <a href={source.source_url} target="_blank" rel="noreferrer">Source <ExternalLink size={13} /></a>}</div></article>)}</div></div>
}
