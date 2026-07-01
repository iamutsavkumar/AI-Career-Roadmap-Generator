export default function AuthSidePanel() {
  return (
    <div className="hidden lg:flex lg:w-[460px] shrink-0 bg-ink relative overflow-hidden flex-col justify-between p-10">
      {/* Subtle dotted texture, like a topographic survey */}
      <div
        className="absolute inset-0 opacity-[0.07]"
        style={{
          backgroundImage: 'radial-gradient(circle, #FAF7F0 1px, transparent 1px)',
          backgroundSize: '18px 18px',
        }}
        aria-hidden="true"
      />

      <div className="relative z-10 flex items-center gap-2.5">
        <svg width="26" height="18" viewBox="0 0 28 20" fill="none" aria-hidden="true">
          <path
            d="M2 17C7 17 7 3 13 3C19 3 19 17 26 17"
            stroke="#FF6B35"
            strokeWidth="2"
            strokeLinecap="round"
            strokeDasharray="1 4.2"
          />
          <circle cx="2" cy="17" r="2" fill="#FAF7F0" />
          <circle cx="13" cy="3" r="2" fill="#FF6B35" />
          <circle cx="26" cy="17" r="2" fill="#7C9885" />
        </svg>
        <span className="font-display font-semibold text-lg text-paper tracking-tight">
          Waypoint
        </span>
      </div>

      {/* The signature element: a literal route from "Skills" to "Role", with the
          gap between them marked the way a trailhead sign marks distance remaining. */}
      <div className="relative z-10">
        <svg viewBox="0 0 380 220" width="100%" height="220" fill="none">
          <path
            d="M20 190 C 90 190, 90 60, 160 60 S 230 190, 300 190 S 340 100, 360 40"
            stroke="#3D4759"
            strokeWidth="2"
            strokeDasharray="1 7"
            strokeLinecap="round"
          />
          {/* Start node: current skills */}
          <circle cx="20" cy="190" r="5" fill="#7C9885" />
          <text x="20" y="210" fill="#A8B0BD" fontSize="11" fontFamily="JetBrains Mono" textAnchor="start">
            YOU ARE HERE
          </text>

          {/* Midpoint: the gap */}
          <circle cx="160" cy="60" r="5" fill="#FF6B35" />
          <text x="160" y="44" fill="#FF6B35" fontSize="11" fontFamily="JetBrains Mono" textAnchor="middle">
            SKILL GAP
          </text>

          {/* End node: target role */}
          <circle cx="360" cy="40" r="6" fill="#FAF7F0" />
          <circle cx="360" cy="40" r="10" stroke="#FAF7F0" strokeWidth="1" opacity="0.4" />
        </svg>
      </div>

      <div className="relative z-10">
        <p className="text-paper font-display text-2xl leading-snug text-balance mb-3">
          Every role you want has a route to it.
        </p>
        <p className="text-sm text-paper/60 leading-relaxed max-w-xs">
          Waypoint charts the exact skills, projects, and certifications between
          where you are and the job you're aiming for.
        </p>
      </div>
    </div>
  )
}
