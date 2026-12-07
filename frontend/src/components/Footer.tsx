
import { ShieldCheck } from "lucide-react";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="brand">
        <ShieldCheck size={22} />
        <span>INTRUST</span>
      </div>

      <p>Helping candidates identify suspicious internship offers.</p>
      <p className="footer-copy">
        © 2026 INTRUST. Evidence-based offer analysis.
      </p>
    </footer>
  );
}
