
import {
  ShieldCheck,
  Search,
  FileText,
  Link as LinkIcon,
  ArrowRight,
  CheckCircle2,
  AlertTriangle,
  LockKeyhole
} from "lucide-react";

import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

export default function Landing() {
  return (
    <>
      <Navbar />

      <main>
        <section className="hero">
          <div className="hero-content">
            <div className="eyebrow">
              <ShieldCheck size={16} />
              SMART INTERNSHIP OFFER PROTECTION
            </div>

            <h1>
              Your career deserves
              <span> trustworthy opportunities.</span>
            </h1>

            <p className="hero-description">
              Analyze internship offers, recruiter messages and suspicious
              links with INTRUST. Identify warning signs before sharing
              your information or accepting an offer.
            </p>

            <div className="hero-actions">
              <a href="/dashboard" className="primary-button">
                Analyze an Offer <ArrowRight size={18} />
              </a>

              <a href="#how-it-works" className="secondary-button">
                Learn More
              </a>
            </div>

            <div className="trust-note">
              <LockKeyhole size={15} />
              Evidence-based analysis. Your safety comes first.
            </div>
          </div>

          <div className="hero-visual">
            <div className="security-card">
              <div className="security-icon">
                <ShieldCheck size={38} />
              </div>

              <span className="card-label">
                INTRUST SECURITY CHECK
              </span>

              <h2>Offer Analysis</h2>

              <div className="scan-row">
                <CheckCircle2 />
                <span>Message indicators checked</span>
                <strong>Done</strong>
              </div>

              <div className="scan-row">
                <AlertTriangle />
                <span>Risk indicators reviewed</span>
                <strong>Done</strong>
              </div>

              <div className="scan-row">
                <Search />
                <span>Company verification</span>
                <strong>Review</strong>
              </div>

              <div className="card-footer">
                <span>ANALYSIS PREVIEW</span>
                <span>Not a guarantee</span>
              </div>
            </div>

            <div className="floating-icon">
              <FileText size={23} />
            </div>

            <div className="floating-icon second">
              <LinkIcon size={23} />
            </div>
          </div>
        </section>

        <section className="features section" id="features">
          <div className="section-heading">
            <span className="eyebrow">WHAT WE CHECK</span>
            <h2>One platform. Three ways to analyze.</h2>
            <p>
              Check the content and links associated with an internship offer.
            </p>
          </div>

          <div className="feature-grid">
            <article className="feature-card">
              <div className="feature-icon"><FileText /></div>
              <h3>Text Analysis</h3>
              <p>
                Review offer letters and recruiter messages for suspicious
                language, payment requests and pressure tactics.
              </p>
            </article>

            <article className="feature-card">
              <div className="feature-icon"><LinkIcon /></div>
              <h3>URL Analysis</h3>
              <p>
                Inspect links for suspicious domains, misleading addresses
                and potential security warning signs.
              </p>
            </article>

            <article className="feature-card">
              <div className="feature-icon"><ShieldCheck /></div>
              <h3>Document Analysis</h3>
              <p>
                Submit PDF or image documents to identify potentially
                concerning offer details.
              </p>
            </article>
          </div>
        </section>

        <section className="how-section section" id="how-it-works">
          <div className="section-heading">
            <span className="eyebrow">SIMPLE PROCESS</span>
            <h2>Make informed decisions.</h2>
          </div>

          <div className="steps-grid">
            <div>
              <span>01</span>
              <h3>Submit</h3>
              <p>Enter offer text, a URL or a document.</p>
            </div>

            <div>
              <span>02</span>
              <h3>Analyze</h3>
              <p>INTRUST checks for relevant risk indicators.</p>
            </div>

            <div>
              <span>03</span>
              <h3>Review</h3>
              <p>Understand the evidence and recommended next steps.</p>
            </div>
          </div>
        </section>

        <section className="about-section section" id="about">
          <ShieldCheck size={32} />
          <h2>Awareness is your first line of defense.</h2>
          <p>
            INTRUST provides evidence-based indicators to help you evaluate
            internship offers. It does not guarantee that an opportunity
            is genuine or fraudulent.
          </p>
        </section>
      </main>

      <Footer />
    </>
  );
}
