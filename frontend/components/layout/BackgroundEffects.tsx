export default function BackgroundEffects() {
  return (
    <div className="pointer-events-none fixed inset-0 z-0 overflow-hidden">
      {/* Blob 1 */}
      <div className="absolute -top-[200px] -left-[200px] h-[600px] w-[600px] rounded-full bg-[var(--accent-primary)] opacity-8 blur-[120px]" />
      
      {/* Blob 2 */}
      <div className="absolute top-[100px] -right-[150px] h-[400px] w-[400px] rounded-full bg-[var(--accent-secondary)] opacity-5 blur-[100px]" />
      
      {/* Blob 3 */}
      <div className="absolute -bottom-[300px] left-1/2 h-[700px] w-[700px] -translate-x-1/2 rounded-full bg-[var(--accent-primary)] opacity-4 blur-[140px]" />

      {/* Grid Pattern */}
      <div 
        className="absolute inset-0 opacity-3"
        style={{
          backgroundImage: `linear-gradient(to right, white 1px, transparent 1px), linear-gradient(to bottom, white 1px, transparent 1px)`,
          backgroundSize: `60px 60px`,
          maskImage: `linear-gradient(to bottom, black 20%, transparent 100%)`,
          WebkitMaskImage: `linear-gradient(to bottom, black 20%, transparent 100%)`,
        }}
      />

      {/* Noise Texture */}
      <div className="absolute inset-0 opacity-[0.025] mix-blend-overlay">
        <svg width="100%" height="100%">
          <filter id="noise">
            <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="3" stitchTiles="stitch" />
          </filter>
          <rect width="100%" height="100%" filter="url(#noise)" />
        </svg>
      </div>
    </div>
  );
}
