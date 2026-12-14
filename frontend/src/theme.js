import { createTheme } from '@mantine/core'

// nustpath design language: a navigation app. Navy frame, teal routes, orange destinations, red only for warnings.
export const COLORS = {
  navy: '#0b1f3a',
  route: '#0d9488', // teal-600
  routeGlow: '#5eead4',
  destination: '#f97316',
  warning: '#dc2626',
  tree: '#2563eb',
}

export const theme = createTheme({
  primaryColor: 'teal',
  fontFamily: "'Inter Variable', system-ui, -apple-system, 'Segoe UI', sans-serif",
  headings: { fontFamily: "'Inter Variable', system-ui, sans-serif", fontWeight: '700' },
  defaultRadius: 'md',
  colors: {
    navy: ['#e8eef7', '#c9d6ea', '#a6bbdc', '#7f9dcc', '#5b80bc', '#3e67a8', '#2e5287', '#203d66', '#142a48', '#0b1f3a'],
  },
  components: {
    Button: { defaultProps: { radius: 'md' } },
    Card: { defaultProps: { radius: 'lg', withBorder: true } },
  },
})
