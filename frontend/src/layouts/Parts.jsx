import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Icon from "../ui/Icon";
import Mascot from "../ui/Mascot";
import { onSoundChange, play, setSoundEnabled, soundEnabled } from "../utils/sound";

export function Logo({ to = "/", size = 40 }) {
  return (
    <Link to={to} className="logo" aria-label="Zumrad — bosh sahifa">
      <Mascot size={size} />
      <span>Zumrad</span>
    </Link>
  );
}

export function SoundToggle() {
  const [on, setOn] = useState(soundEnabled());
  useEffect(() => onSoundChange(setOn), []);
  return (
    <button type="button" className="btn btn--ghost btn--icon" aria-pressed={on} aria-label={on ? "Ovozni o'chirish" : "Ovozni yoqish"}
      onClick={() => { setSoundEnabled(!on); if (!on) setTimeout(() => play("tap"), 30); }}>
      <Icon name={on ? "sound-on" : "sound-off"} />
    </button>
  );
}
