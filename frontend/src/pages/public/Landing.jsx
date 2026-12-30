import { Button, Chip } from "../../ui/kit";
import Mascot from "../../ui/Mascot";
import Icon from "../../ui/Icon";
import { TYPE_META, TypeIcon } from "../../games/meta";
import { useTitle } from "../../hooks/useApi";

const LOOP = [
  { icon: "book", t: "O'rgan", d: "Darslarni o'qi, mavzuni tushun." },
  { icon: "gamepad", t: "O'yna", d: "Savollarga javob ber, xatodan o'rgan." },
  { icon: "chart", t: "O'sib bor", d: "Natijalaring va ballaring to'planadi." },
  { icon: "trophy", t: "Yutuq ol", d: "Haqiqiy yutuqlarni ochib bor." },
];

export default function Landing() {
  useTitle("");
  return (
    <>
      <section className="hero">
        <div className="hero__copy stack" style={{ "--gap": "1.1rem" }}>
          <Chip tone="sun">O'quvchilar va o'qituvchilar uchun</Chip>
          <h1>O'ynab o'rgan,<br />o'rganib <span className="hl">yutib ol!</span></h1>
          <p className="hero__lead">Zumrad — o'quvchilar uchun qiziqarli o'yinlar, o'qituvchilar uchun o'z o'yinini yaratish va sinf natijalarini kuzatish joyi.</p>
          <div className="row">
            <Button to="/register" variant="primary" size="lg">Bepul boshlash</Button>
            <Button to="/login" size="lg">Kirish</Button>
          </div>
        </div>
        <div className="hero__art" aria-hidden="true">
          <div className="hero__blob" />
          <Mascot mood="cheer" size={230} className="mascot--bob" />
          {Object.entries(TYPE_META).map(([k, m], i) => (
            <span key={k} className={`hero__tile hero__tile--${i}`} data-tone={m.tone}><TypeIcon type={k} size={30} /></span>
          ))}
        </div>
      </section>

      <section className="loop" aria-labelledby="loop-h">
        <h2 id="loop-h" className="sr-only">Qanday ishlaydi</h2>
        <ol className="loop__list">
          {LOOP.map((s, i) => (
            <li key={s.t} className="loop__step">
              <span className="loop__num">{i + 1}</span>
              <Icon name={s.icon} size={28} />
              <h3>{s.t}</h3>
              <p className="muted">{s.d}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="teachers card card--grape">
        <div className="stack" style={{ "--gap": "0.8rem" }}>
          <h2>O'qituvchimisiz? O'yinni o'zingiz yarating</h2>
          <p>To'rt xil o'yin turi, rasm qo'shish, oldindan ko'rish, sinfga topshirish va har bir savol bo'yicha natijalarni ko'rish.</p>
          <ul className="types-inline">
            {Object.entries(TYPE_META).map(([k, m]) => (
              <li key={k}><Chip tone={m.tone}><TypeIcon type={k} size={18} /> {m.label}</Chip></li>
            ))}
          </ul>
          <div><Button to="/register" variant="sun">O'qituvchi sifatida boshlash</Button></div>
        </div>
        <Mascot mood="think" size={150} />
      </section>
    </>
  );
}
