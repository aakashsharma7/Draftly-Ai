import { ImageResponse } from 'next/og'

export const alt = 'Draftly.ai - Premium AI SaaS'
export const size = { width: 1200, height: 630 }
export const contentType = 'image/png'

export default async function Image() {
  return new ImageResponse(
    (
      <div
        style={{
          background: 'linear-gradient(to bottom right, #050508, #13131e)',
          width: '100%',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <div style={{ color: '#6c47ff', fontSize: 130, fontWeight: 800, letterSpacing: '-0.05em' }}>
          Draftly.ai
        </div>
        <div style={{ color: '#8888aa', fontSize: 40, marginTop: 20 }}>
          The New Era of Artificial Intelligence
        </div>
      </div>
    ),
    { ...size }
  )
}
