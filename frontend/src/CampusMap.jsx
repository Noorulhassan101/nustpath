import L from 'leaflet'
import { useEffect, useMemo, useState } from 'react'
import { CircleMarker, MapContainer, Marker, Polyline, TileLayer, Tooltip, useMap } from 'react-leaflet'
import { CATEGORY_COLORS, fmtMinutes } from './api'
import { COLORS } from './theme'

// Light, minimal basemap (CARTO Positron, OpenStreetMap data) so routes and pins stand out.
const TILES = 'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png'
const ATTRIBUTION =
  '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'

// Two short strokes forming an arrowhead at `to`, about 12 m long, drawn as part of the same line.
function arrowHead(from, to) {
  const cos = Math.cos((to[0] * Math.PI) / 180)
  const dx = (to[1] - from[1]) * cos
  const dy = to[0] - from[0]
  const len = Math.hypot(dx, dy) || 1
  const size = 0.00011
  const ux = dx / len
  const uy = dy / len
  const wing = (angle) => {
    const c = Math.cos(angle)
    const s = Math.sin(angle)
    const wx = -(ux * c - uy * s) * size
    const wy = -(ux * s + uy * c) * size
    return [to[0] + wy, to[1] + wx / cos]
  }
  return [wing(0.5), to, wing(-0.5)]
}

// Map pins (start = teal, destination = orange) that drop in and pulse.
const pin = (kind) =>
  L.divIcon({
    className: '',
    html: `<div class="pin pin-${kind}"><span class="pin-pulse"></span><span class="pin-head"></span></div>`,
    iconSize: [30, 42],
    iconAnchor: [15, 40],
  })
const PINS = { start: pin('start'), end: pin('end') }

// A route that draws itself from start to end, like a navigation app.
function DrawnRoute({ positions, style, duration = 900 }) {
  const [count, setCount] = useState(2)
  useEffect(() => {
    let frame
    const t0 = performance.now()
    const tick = (now) => {
      const k = Math.min(1, (now - t0) / duration)
      setCount(Math.max(2, Math.ceil(k * positions.length)))
      if (k < 1) frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [positions, duration])
  return (
    <>
      <Polyline positions={positions.slice(0, count)} pathOptions={{ ...style, color: '#ffffff', weight: style.weight + 4, opacity: 0.9 }} />
      <Polyline positions={positions.slice(0, count)} pathOptions={style} />
    </>
  )
}

// Fly the map to fit whatever was just found.
function FlyTo({ points }) {
  const map = useMap()
  useEffect(() => {
    if (!points || points.length < 2) return
    map.flyToBounds(L.latLngBounds(points), { padding: [60, 60], duration: 0.8, maxZoom: 18 })
  }, [points, map])
  return null
}

// The campus map: basemap, walkways, places, and whatever the active tab highlights.
export default function CampusMap({ campus, highlight, onPlaceClick }) {
  const bounds = useMemo(() => {
    const lats = campus.places.map((p) => p.lat)
    const lons = campus.places.map((p) => p.lon)
    return [
      [Math.min(...lats), Math.min(...lons)],
      [Math.max(...lats), Math.max(...lons)],
    ]
  }, [campus])

  const {
    route,
    tree,
    placeColors,
    placeMinutes,
    selected = [],
    lines = [],
    arrows = [],
    nodes = null,
    pins = [],
    fit = null,
  } = highlight
  const walkwayOpacity = nodes ? 0.12 : 0.35
  const byId = useMemo(() => Object.fromEntries(campus.places.map((p) => [p.id, p])), [campus])

  return (
    <MapContainer bounds={bounds} boundsOptions={{ padding: [20, 20] }} preferCanvas className="map">
      <TileLayer url={TILES} attribution={ATTRIBUTION} subdomains="abcd" maxZoom={20} />
      <Polyline positions={campus.walkways} pathOptions={{ color: '#64748b', weight: 1.5, opacity: walkwayOpacity }} />
      <Polyline
        positions={campus.manual_links}
        pathOptions={{ color: '#64748b', weight: 1.5, opacity: walkwayOpacity, dashArray: '4 4' }}
      />
      {tree && <Polyline positions={tree} pathOptions={{ color: COLORS.tree, weight: 3, opacity: 0.75 }} />}
      {route && <DrawnRoute positions={route} style={{ color: COLORS.route, weight: 6, opacity: 1, lineCap: 'round' }} />}
      {lines.map((line) =>
        line.animate ? (
          <DrawnRoute key={line.key} positions={line.positions} style={line.style} />
        ) : (
          <Polyline key={line.key} positions={line.positions} pathOptions={line.style}>
            {line.label && <Tooltip sticky>{line.label}</Tooltip>}
          </Polyline>
        ),
      )}
      {arrows.map((a) => (
        <Polyline key={a.key} positions={[a.from, a.to, ...arrowHead(a.from, a.to)]} pathOptions={a.style}>
          {a.label && <Tooltip sticky>{a.label}</Tooltip>}
        </Polyline>
      ))}
      {nodes &&
        nodes.map((n) => (
          <CircleMarker
            key={n.key}
            center={[n.lat, n.lon]}
            radius={n.radius}
            pathOptions={{ color: n.stroke, weight: n.strokeWidth, fillColor: n.fill, fillOpacity: 1 }}
            eventHandlers={{ click: () => n.onClick?.() }}
          >
            <Tooltip direction="top" offset={[0, -6]} permanent={n.permanentLabel}>
              {n.label}
            </Tooltip>
          </CircleMarker>
        ))}
      {!nodes &&
        campus.places.map((p) => {
          const isSelected = selected.includes(p.id)
          const fill = placeColors?.[p.id] ?? CATEGORY_COLORS[p.category]
          return (
            <CircleMarker
              key={p.id}
              center={[p.lat, p.lon]}
              radius={isSelected ? 8 : 5.5}
              pathOptions={{ color: isSelected ? COLORS.navy : '#fff', weight: isSelected ? 3 : 1.5, fillColor: fill, fillOpacity: 0.95 }}
              eventHandlers={{ click: () => onPlaceClick(p.id) }}
            >
              <Tooltip direction="top" offset={[0, -6]}>
                <strong>{p.name}</strong>
                <br />
                <span style={{ textTransform: 'capitalize' }}>{p.category}</span>
                {placeMinutes?.[p.id] !== undefined && ` · ${fmtMinutes(placeMinutes[p.id])}`}
              </Tooltip>
            </CircleMarker>
          )
        })}
      {pins.map(({ id, kind }) =>
        byId[id] ? (
          <Marker key={`${kind}-${id}`} position={[byId[id].lat, byId[id].lon]} icon={PINS[kind]}>
            <Tooltip direction="top" offset={[0, -38]}>
              {kind === 'start' ? 'Start: ' : 'Destination: '}
              {byId[id].name}
            </Tooltip>
          </Marker>
        ) : null,
      )}
      <FlyTo points={fit} />
    </MapContainer>
  )
}
