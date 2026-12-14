import { createTheme } from '@mantine/core'

// nustpath design language: NUST blue. Deep NUST blue for the frame and actions, sky blue for routes,
// gold for destinations and highlights, red only for warnings. Text is always dark on light (or white on blue).
export const COLORS = {
  nust: '#003366',
  route: '#0ea5e9', // sky-500
  routeDark: '#0369a1',
  destination: '#f59e0b', // gold
  warning: '#dc2626',
  tree: '#1d4ed8',
}

const nust = ['#e6eef7', '#c4d6ea', '#9dbbdd', '#7399cc', '#4a76b8', '#2a5aa3', '#174a8f', '#0d3d78', '#003366', '#002247']
const sky = ['#e0f2fe', '#bae6fd', '#7dd3fc', '#38bdf8', '#0ea5e9', '#0284c7', '#0369a1', '#075985', '#0c4a6e', '#082f49']
const gold = ['#fffbeb', '#fef3c7', '#fde68a', '#fcd34d', '#fbbf24', '#f59e0b', '#d97706', '#b45309', '#92400e', '#78350f']

export const theme = createTheme({
  primaryColor: 'nust',
  primaryShade: 8, // filled buttons are #003366
  fontFamily: "'Inter Variable', system-ui, -apple-system, 'Segoe UI', sans-serif",
  headings: { fontFamily: "'Inter Variable', system-ui, sans-serif", fontWeight: '700' },
  defaultRadius: 'md',
  colors: { nust, navy: nust, sky, gold },
  components: {
    Button: { defaultProps: { radius: 'md' } },
    Card: { defaultProps: { radius: 'lg', withBorder: true } },
  },
})
