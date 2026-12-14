import L from 'leaflet'
import { useEffect, useMemo, useState } from 'react'
import { CircleMarker, MapContainer, Marker, Polyline, TileLayer, Tooltip, useMap } from 'react-leaflet'
import { CATEGORY_COLORS, fmtMinutes } from './api'
import { metres, walked } from './routeMath'
import { COLORS } from './theme'

// OpenStreetMap's standard tiles (free, no key), softened with CSS (.map .leaflet-tile-pane) so routes stand out.
const TILES = 'https://tile.openstreetmap.org/{z}/{x}/{y}.png'
const ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'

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

const FLY_SECONDS = 0.8

// A route that draws itself at a steady walking pace along the real path, with a walker dot at its head.
// It waits for the map to finish flying, so the drawing is never hidden by the zoom.
function DrawnRoute({ positions, style, delay = FLY_SECONDS * 1000 + 100, walker = true }) {
  const cum = useMemo(() => {
    const out = [0]
    for (let i = 1; i < positions.length; i++) out.push(out[i - 1] + metres(positions[i - 1], positions[i]))
    return out
  }, [positions])
  const total = cum[cum.length - 1]
  const duration = Math.min(3200, Math.max(1400, total * 2.2)) // ~2 ms per metre, 1.4–3.2 s
  const [d, setD] = useState(0)

  useEffect(() => {
    let frame
    let t0 = null
    const ease = (k) => (k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2)
    const tick = (now) => {
      t0 ??= now + delay
      const k = Math.max(0, Math.min(1, (now - t0) / duration))
      setD(ease(k) * total)
      if (k < 1) frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [positions, total, duration, delay])

  const shown = walked(positions, cum, d)
  const head = shown[shown.length - 1]
  const done = d >= total
  return (
    <>
      <Polyline positions={positions} pathOptions={{ ...style, opacity: 0.18, dashArray: '2 8' }} />
      <Polyline positions={shown} pathOptions={{ ...style, color: '#ffffff', weight: style.weight + 5, opacity: 0.95 }} />
      <Polyline positions={shown} pathOptions={style} />
      {walker && !done && (
        <CircleMarker
          center={head}
          radius={7}
          pathOptions={{ color: '#ffffff', weight: 3, fillColor: style.color, fillOpacity: 1, className: 'walker' }}
        />
      )}
    </>
  )
}

// Fly the map to fit whatever was just found.
function FlyTo({ points }) {
  const map = useMap()
  useEffect(() => {
    if (!points || points.length < 2) return
    map.flyToBounds(L.latLngBounds(points), { padding: [60, 60], duration: FLY_SECONDS, maxZoom: 18 })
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
      <TileLayer url={TILES} attribution={ATTRIBUTION} maxZoom={19} />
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
