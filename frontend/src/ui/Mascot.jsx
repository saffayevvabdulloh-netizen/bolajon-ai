// Zumi - the Zumrad mascot. Moods: happy | cheer | think | sleepy
export default function Mascot({ mood = "happy", size = 120, className = "", label }) {
  const eye = (cx) => {
    if (mood === "cheer") return <path d={`M${cx - 6} 52 q6 -9 12 0`} stroke="#1f2347" strokeWidth="4" fill="none" strokeLinecap="round" />;
    if (mood === "sleepy") return <path d={`M${cx - 6} 52 q6 6 12 0`} stroke="#1f2347" strokeWidth="4" fill="none" strokeLinecap="round" />;
    const look = mood === "think" ? [-2, -2] : [1, 1];
    return (
      <g>
        <circle cx={cx} cy="52" r="9" fill="#fff" stroke="#1f2347" strokeWidth="3.5" />
        <circle cx={cx + look[0]} cy={52 + look[1]} r="4" fill="#1f2347" />
        <circle cx={cx + look[0] + 1.5} cy={52 + look[1] - 1.5} r="1.3" fill="#fff" />
      </g>
    );
  };
  return (
    <svg className={`mascot mascot--${mood} ${className}`} width={size} height={size} viewBox="0 0 120 120"
      role={label ? "img" : undefined} aria-label={label} aria-hidden={label ? undefined : true}>
      {/* feet */}
      <path d="M44 106h-8M44 106l-5 5M44 106l5 5M76 106h8M76 106l-5 5M76 106l5 5" stroke="#1f2347" strokeWidth="4" strokeLinecap="round" fill="none" />
      {/* tuft */}
      <path d="M52 18q-2 -10 -8 -12M60 17q0 -11 0 -13M68 18q2 -10 8 -12" stroke="#1f2347" strokeWidth="4" strokeLinecap="round" fill="none" />
      {/* wings */}
      <g className="mascot__wing mascot__wing--l"><ellipse cx="17" cy={mood === "cheer" ? 56 : 72} rx="9" ry="17" transform={mood === "cheer" ? "rotate(-28 17 56)" : ""} fill="#17a583" stroke="#1f2347" strokeWidth="4" /></g>
      <g className="mascot__wing mascot__wing--r"><ellipse cx="103" cy={mood === "cheer" ? 56 : 72} rx="9" ry="17" transform={mood === "cheer" ? "rotate(28 103 56)" : ""} fill="#17a583" stroke="#1f2347" strokeWidth="4" /></g>
      {/* body */}
      <ellipse cx="60" cy="64" rx="42" ry="44" fill="#1fb892" stroke="#1f2347" strokeWidth="4.5" />
      <ellipse cx="60" cy="82" rx="26" ry="22" fill="#d9f6ec" />
      {/* face */}
      {eye(42)}{eye(78)}
      {mood === "think" && <path d="M33 38q9 -6 18 -1" stroke="#1f2347" strokeWidth="3.5" fill="none" strokeLinecap="round" />}
      <ellipse cx="29" cy="68" rx="6" ry="4" fill="#ffb3a7" opacity=".95" /><ellipse cx="91" cy="68" rx="6" ry="4" fill="#ffb3a7" opacity=".95" />
      <path d="M52 66h16l-8 12z" fill="#ffc53d" stroke="#1f2347" strokeWidth="3.5" strokeLinejoin="round" />
      {mood === "think" && <text x="96" y="22" fontSize="26" fontWeight="800" fill="#1f2347" fontFamily="Baloo 2, sans-serif">?</text>}
      {mood === "cheer" && <g fill="#ffc53d" stroke="#1f2347" strokeWidth="2"><path d="M100 14l3 7 7 3-7 3-3 7-3-7-7-3 7-3z" /><path d="M16 22l2 5 5 2-5 2-2 5-2-5-5-2 5-2z" /></g>}
      {mood === "sleepy" && <text x="92" y="24" fontSize="22" fontWeight="800" fill="#565b80" fontFamily="Baloo 2, sans-serif">z</text>}
    </svg>
  );
}
