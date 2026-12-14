import { useMemo } from 'react'
import { CircleMarker, MapContainer, Polyline, TileLayer, Tooltip } from 'react-leaflet'
import { CATEGORY_COLORS, fmtMinutes } from './api'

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

  const { route, tree, placeColors, placeMinutes, selected = [] } = highlight

  return (
    <MapContainer bounds={bounds} boundsOptions={{ padding: [20, 20] }} preferCanvas className="map">
      <TileLayer
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        maxZoom={19}
      />
      <Polyline positions={campus.walkways} pathOptions={{ color: '#555', weight: 1.5, opacity: 0.5 }} />
      <Polyline
        positions={campus.manual_links}
        pathOptions={{ color: '#555', weight: 1.5, opacity: 0.5, dashArray: '4 4' }}
      />
      {tree && <Polyline positions={tree} pathOptions={{ color: '#1d4ed8', weight: 3, opacity: 0.8 }} />}
      {route && <Polyline positions={route} pathOptions={{ color: '#dc2626', weight: 6, opacity: 0.9 }} />}
      {campus.places.map((p) => {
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
