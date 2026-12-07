import { useQuery } from '@tanstack/react-query'
import { divIcon, LatLngBounds } from 'leaflet'
import { CircleMarker, MapContainer, Marker, Popup, TileLayer, Tooltip, useMap } from 'react-leaflet'
import { useEffect, useState } from 'react'
import { Layers, LocateFixed, MapPin, RefreshCw, Search } from 'lucide-react'
import 'leaflet/dist/leaflet.css'

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8001/api/v1'
const INDIA_CENTER: [number, number] = [22.5, 79]
type MapIncident = { incident_id: string; title: string; incident_type: string; locality: string; city: string; severity: string; status: string; latitude: number; longitude: number; rainfall_mm: number; department: string; confidence: number; is_synthetic: boolean }
type MapIncidentPage = { items: MapIncident[]; total: number; page: number; page_size: number; total_pages: number }
type LocationOptions = { states: string[]; cities: { name: string; state: string }[] }
const severityColors: Record<string, string> = { Critical: '#dc2626', High: '#d97706', Medium: '#2563eb', Low: '#15803d' }
const incidentIcon = (severity: string) => divIcon({ className: 'incident-pin-wrap', html: `<span class="incident-pin" style="--pin-color:${severityColors[severity] ?? '#64748b'}"><span></span></span>`, iconSize: [28, 36], iconAnchor: [14, 34], popupAnchor: [0, -30] })
const mapLayers = {
  satellite: { label: 'Satellite', url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', attribution: '&copy; Esri, Maxar, Earthstar Geographics, and the GIS User Community' },
  street: { label: 'GPS street map', url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', attribution: '&copy; Esri, HERE, Garmin, Intermap, increment P Corp., GEBCO, USGS, FAO, NPS, NRCAN, GeoBase, IGN, Kadaster NL, Ordnance Survey, Esri Japan, METI, and the GIS User Community' },
} as const

function MapControls({ onLocation, layer, onToggleLayer }: { onLocation: (message: string, coordinates?: [number, number]) => void; layer: keyof typeof mapLayers; onToggleLayer: () => void }) {
  const map = useMap()
  const locate = () => {
    if (!navigator.geolocation) { onLocation('Location access is not supported by this browser.'); return }
    onLocation('Requesting your current location...')
    navigator.geolocation.getCurrentPosition(({ coords }) => { const coordinates: [number, number] = [coords.latitude, coords.longitude]; map.setView(coordinates, 13); window.dispatchEvent(new CustomEvent('civora-location', { detail: coordinates })); onLocation('Showing incidents within 25 km of your current location.') }, ({ message }) => onLocation(`Location access was not granted: ${message}`), { enableHighAccuracy: true, timeout: 10000 })
  }
  const nextLayer = layer === 'satellite' ? 'street' : 'satellite'
  return <div className="map-controls"><button className="map-control" onClick={() => map.setView(INDIA_CENTER, 5)} title="Reset India view" aria-label="Reset India view"><MapPin size={16} /></button><button className="map-control" onClick={locate} title="Use my current location" aria-label="Use my current location"><LocateFixed size={16} /></button><button className="map-control" onClick={onToggleLayer} title={`Switch to ${mapLayers[nextLayer].label}`} aria-label={`Switch map to ${mapLayers[nextLayer].label}`}><Layers size={16} /></button></div>
}

function distanceInKm(from: [number, number], to: [number, number]) {
  const earthRadius = 6371
  const radians = (value: number) => value * Math.PI / 180
  const latitudeDelta = radians(to[0] - from[0])
  const longitudeDelta = radians(to[1] - from[1])
  const latitude = radians(from[0])
  const targetLatitude = radians(to[0])
  const value = Math.sin(latitudeDelta / 2) ** 2 + Math.cos(latitude) * Math.cos(targetLatitude) * Math.sin(longitudeDelta / 2) ** 2
  return earthRadius * 2 * Math.atan2(Math.sqrt(value), Math.sqrt(1 - value))
}

function FitMapToIncidents({ incidents }: { incidents: MapIncident[] }) {
  const map = useMap()
  useEffect(() => {
    if (!incidents.length) return
    const bounds = new LatLngBounds(incidents.map(({ latitude, longitude }) => [latitude, longitude] as [number, number]))
    map.fitBounds(bounds, { padding: [35, 35], maxZoom: 13, animate: false })
  }, [incidents, map])
  return null
}

export function MapView() {
  const [search, setSearch] = useState('')
  const [state, setState] = useState('')
  const [city, setCity] = useState('')
  const [severity, setSeverity] = useState('')
  const [layer, setLayer] = useState<keyof typeof mapLayers>('street')
  const [selected, setSelected] = useState<MapIncident | null>(null)
  const [locationMessage, setLocationMessage] = useState('')
  const [currentLocation, setCurrentLocation] = useState<[number, number] | null>(null)
  const locations = useQuery<LocationOptions>({ queryKey: ['incident-locations'], queryFn: async () => (await fetch(`${API_URL}/incidents/locations`)).json() })
  const cities = (locations.data?.cities ?? []).filter(item => !state || item.state === state)
  const incidents = useQuery<MapIncidentPage>({ queryKey: ['map-incidents', search, state, city, severity, currentLocation], queryFn: async () => { const params = new URLSearchParams({ page: '1', page_size: '500' }); if (search.trim()) params.set('search', search.trim()); if (state) params.set('state', state); if (city) params.set('city', city); if (severity) params.set('severity', severity); if (currentLocation) { params.set('latitude', String(currentLocation[0])); params.set('longitude', String(currentLocation[1])); params.set('radius_km', '25') } const response = await fetch(`${API_URL}/maps/incidents?${params}`); if (!response.ok) throw new Error('Unable to load mapped incidents.'); return response.json() } })
  const allRows = incidents.data?.items ?? []
  const rows = currentLocation ? allRows.filter((incident) => distanceInKm(currentLocation, [incident.latitude, incident.longitude]) <= 25) : allRows
  useEffect(() => { const handleLocation = (event: Event) => setCurrentLocation((event as CustomEvent<[number, number]>).detail); window.addEventListener('civora-location', handleLocation); return () => window.removeEventListener('civora-location', handleLocation) }, [])
  useEffect(() => { if (selected && !rows.some((incident) => incident.incident_id === selected.incident_id)) setSelected(null) }, [selected, rows])
  return <div className="geo-view">
    <div className="geo-toolbar"><div><p className="eyebrow">GEOSPATIAL INTELLIGENCE</p><h2>India GeoView</h2><span>{rows.length} visible incidents · {mapLayers[layer].label} base layer · India-wide coverage</span></div><div className="geo-actions"><label className="map-search"><Search size={14} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search incident, locality or city" aria-label="Search mapped incidents" /></label><select className="select-btn" value={state} onChange={(event) => { setState(event.target.value); setCity(''); setCurrentLocation(null) }} aria-label="Filter map by state"><option value="">All states</option>{(locations.data?.states ?? []).map(item => <option key={item}>{item}</option>)}</select><select className="select-btn" value={city} onChange={(event) => { setCity(event.target.value); setCurrentLocation(null) }} aria-label="Filter map by city"><option value="">All cities</option>{cities.map(item => <option key={item.name} value={item.name}>{item.name}</option>)}</select><select className="select-btn" value={severity} onChange={(event) => setSeverity(event.target.value)}><option value="">All severities</option><option>Critical</option><option>High</option><option>Medium</option><option>Low</option></select><button className="select-btn" onClick={() => incidents.refetch()}><RefreshCw size={14} /> Refresh</button>{currentLocation && <button className="select-btn" onClick={() => { setCurrentLocation(null); setLocationMessage('Showing all incidents for the selected filters.') }}>Show all</button>}</div></div>
    {locationMessage && <div className="health-banner map-location-message"><div className="health-icon"><LocateFixed size={16} /></div><span>{locationMessage}</span></div>}
    {incidents.isError && <div className="civora-alert error">Unable to load mapped incidents. Check that the API is running.</div>}
    <div className="map-layout"><div className="map-card"><MapContainer center={INDIA_CENTER} zoom={5} minZoom={4} scrollWheelZoom className="leaflet-map"><TileLayer key={layer} attribution={mapLayers[layer].attribution} url={mapLayers[layer].url} maxZoom={19} /><FitMapToIncidents incidents={rows} />{currentLocation && <CircleMarker center={currentLocation} radius={9} pathOptions={{ color: '#0f766e', fillColor: '#2dd4bf', fillOpacity: 0.85 }}><Popup>Your current location. Nearby results are limited to 25 km.</Popup></CircleMarker>}{rows.map((incident) => <Marker key={incident.incident_id} position={[incident.latitude, incident.longitude]} icon={incidentIcon(incident.severity)} eventHandlers={{ click: () => setSelected(incident) }}><Tooltip direction="top" offset={[0, -25]}>{incident.title}</Tooltip><Popup><strong>{incident.incident_id}</strong><br />{incident.title}<br /><small>{incident.city} · {incident.severity} · {incident.status}</small></Popup></Marker>)}<MapControls layer={layer} onToggleLayer={() => setLayer((current) => current === 'satellite' ? 'street' : 'satellite')} onLocation={setLocationMessage} /></MapContainer><div className="map-legend"><strong>Severity</strong>{Object.entries(severityColors).map(([name, color]) => <span key={name}><i style={{ background: color }} />{name}</span>)}</div></div>
      <aside className="map-side-panel">{selected ? <><div className="side-heading"><div><p className="eyebrow">SELECTED INCIDENT</p><h3>{selected.incident_id}</h3></div><button className="close-btn" onClick={() => setSelected(null)} aria-label="Close incident details">×</button></div><span className={`severity ${selected.severity.toLowerCase()}`}>{selected.severity}</span><h4>{selected.title}</h4><p className="detail-copy">{selected.incident_type} reported in {selected.locality}, {selected.city}. This is a synthetic demo record and does not confirm a real-world obstruction.</p><div className="detail-list"><span><b>City</b>{selected.city}</span><span><b>Locality</b>{selected.locality}</span><span><b>Status</b>{selected.status}</span><span><b>Department</b>{selected.department}</span><span><b>Rainfall</b>{selected.rainfall_mm} mm</span><span><b>Confidence</b>{Math.round(selected.confidence * 100)}%</span></div><div className="provenance"><MapPin size={15} /><span>Position comes from the incident dataset. Proximity does not prove impact.</span></div></> : <div className="map-empty"><div className="empty-icon"><Search size={20} /></div><h3>{incidents.isError ? 'Unable to load incidents' : rows.length ? 'Select an incident' : 'No incidents match'}</h3><p>{incidents.isError ? 'The API is unavailable. Start the backend and refresh this page.' : rows.length ? 'Search for a locality or hover over a visible pin, then select it to inspect the details.' : 'Try a different search or severity filter.'}</p></div>}</aside>
    </div>
  </div>
}
