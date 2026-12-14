import { useMemo } from 'react'
import { CircleMarker, MapContainer, Polyline, TileLayer, Tooltip } from 'react-leaflet'
import { CATEGORY_COLORS, fmtMinutes } from './api'

// Two short strokes forming an arrowhead at `to`, about 12 m long, drawn as part of the same line.
function arrowHead(from, to) {
  const cos = Math.cos((to[0] * Math.PI) / 180)
  const dx = (to[1] - from[1]) * cos
  const dy = to[0] - from[0]
  const len = Math.hypot(dx, dy) || 1
  const size = 0.00011 // degrees of latitude, ~12 m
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

// The campus map: OpenStreetMap background, walkways, places, and whatever the active tab highlights.
export default function CampusMap({ campus, highlight, onPlaceClick }) {
  const bounds = useMemo(() => {
    const lats = campus.places.map((p) => p.lat)
    const lons = campus.places.map((p) => p.lon)
    return [
      [Math.min(...lats), Math.min(...lons)],
      [Math.max(...lats), Math.max(...lons)],
    ]
  }, [campus])

  const { route, tree, placeColors, placeMinutes, selected = [], lines = [], arrows = [], nodes = null } = highlight
  const walkwayOpacity = nodes ? 0.15 : 0.5 // the animation draws its own graph on top

  return (
    <MapContainer bounds={bounds} boundsOptions={{ padding: [20, 20] }} preferCanvas className="map">
      <TileLayer
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        maxZoom={19}
      />
      <Polyline positions={campus.walkways} pathOptions={{ color: '#555', weight: 1.5, opacity: walkwayOpacity }} />
      <Polyline
        positions={campus.manual_links}
        pathOptions={{ color: '#555', weight: 1.5, opacity: walkwayOpacity, dashArray: '4 4' }}
      />
      {tree && <Polyline positions={tree} pathOptions={{ color: '#1d4ed8', weight: 3, opacity: 0.8 }} />}
      {route && <Polyline positions={route} pathOptions={{ color: '#dc2626', weight: 6, opacity: 0.9 }} />}
      {lines.map((line) => (
        <Polyline key={line.key} positions={line.positions} pathOptions={line.style}>
          {line.label && <Tooltip sticky>{line.label}</Tooltip>}
        </Polyline>
      ))}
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
      {!nodes && campus.places.map((p) => {
        const isSelected = selected.includes(p.id)
        const fill = placeColors?.[p.id] ?? CATEGORY_COLORS[p.category]
        return (
          <CircleMarker
            key={p.id}
            center={[p.lat, p.lon]}
            radius={isSelected ? 9 : 6}
            pathOptions={{ color: isSelected ? '#111' : '#fff', weight: isSelected ? 3 : 1, fillColor: fill, fillOpacity: 0.95 }}
            eventHandlers={{ click: () => onPlaceClick(p.id) }}
          >
            <Tooltip direction="top" offset={[0, -6]}>
              <strong>{p.name}</strong>
              <br />
              {p.category}
              {placeMinutes?.[p.id] !== undefined && ` · ${fmtMinutes(placeMinutes[p.id])}`}
            </Tooltip>
          </CircleMarker>
        )
      })}
    </MapContainer>
  )
}
