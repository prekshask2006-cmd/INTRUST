
import { useState } from "react";
import {
  FileText,
  ShieldCheck,
  AlertTriangle,
  LoaderCircle,
  CheckCircle,
} from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

interface Finding {
  category: string;
  severity: string;
  evidence: string;
  explanation: string;
}

interface AnalysisResult {
  status: string;
  analysis_type: string;
  risk_score: number;
  risk_level: string;
  summary: string;
  findings: Finding[];
  recommendations: string[];
  claimed_company?: string | null;
}

export default function TextAnalyzer() {
  const [text, setText] = useState("");
  const [company, setCompany] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<AnalysisResult | null>(null);

  async function analyzeOffer() {
    if (text.trim().length < 30) {
      setError("Please enter at least 30 characters.");
      return;
    }

    setError("");
    setResult(null);
    setLoading(true);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/api/v1/analyze/text",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            text,
            claimed_company: company || null,
            source_type: "internship_offer"
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Analysis failed. Please check your input."
        );
      }

      setResult(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to connect to the analysis server."
      );
    } finally {
      setLoading(false);
    }
  }

  function getRiskColor(level: string) {
    switch (level.toLowerCase()) {
      case "high":
      case "critical":
        return "#ef4444";
      case "medium":
        return "#f59e0b";
      default:
        return "#16a34a";
    }
  }

  function formatCategory(category: string) {
    return category.replaceAll("_", " ");
  }

  return (
    <>
      <Navbar />

      <main className="analyzer-page">
        <div className="analyzer-page-header">
          <span className="eyebrow">
            <ShieldCheck size={15} /> INTRUST TEXT SECURITY
          </span>

          <h1>Internship Offer Text Analyzer</h1>

          <p>
            Check recruiter messages, internship offers and job descriptions
            for suspicious indicators.
          </p>
        </div>

        <div className="analyzer-form">
          <label htmlFor="company">Claimed Company (Optional)</label>

          <input
            id="company"
            type="text"
            placeholder="e.g. Google, Microsoft, Infosys"
            value={company}
            onChange={(e) => setCompany(e.target.value)}
          />

          <label htmlFor="offerText">Paste Your Internship Offer</label>

          <textarea
            id="offerText"
            rows={11}
            maxLength={10000}
            placeholder="Paste the complete internship offer letter, recruiter message or job description here..."
            value={text}
            onChange={(e) => setText(e.target.value)}
          />

          <div className="character-count">
            {text.length} / 10,000 characters (minimum 30)
          </div>

          {error && (
            <div className="analyzer-error">
              <AlertTriangle size={17} />
              {error}
            </div>
          )}

          <button
            className="analyze-submit"
            onClick={analyzeOffer}
            disabled={loading}
          >
            {loading ? (
              <>
                <LoaderCircle className="spin" size={19} />
                Analyzing Offer...
              </>
            ) : (
              <>
                <ShieldCheck size={19} />
                Analyze Internship Offer
              </>
            )}
          </button>

          <div className="analyzer-disclaimer">
            <ShieldCheck size={16} />
            INTRUST provides risk indicators, not a guarantee of authenticity.
          </div>
        </div>

        {result && (
          <section className="analysis-results">
            <div className="results-heading">
              <div>
                <span className="eyebrow">ANALYSIS REPORT</span>
                <h2>Offer Analysis Results</h2>
              </div>
              <CheckCircle size={28} color="#16a34a" />
            </div>

            <div className="risk-overview">
              <div
                className="risk-score-circle"
                style={{
                  borderColor: getRiskColor(result.risk_level)
                }}
              >
                <strong>{result.risk_score}</strong>
                <span>/ 100</span>
              </div>

              <div className="risk-details">
                <span>Detected Risk Level</span>
                <h2 style={{ color: getRiskColor(result.risk_level) }}>
                  {result.risk_level.toUpperCase()}
                </h2>
                <p>{result.summary}</p>
              </div>
            </div>

            <div className="results-section">
              <h3>
                <AlertTriangle size={19} />
                Detected Warning Signs ({result.findings.length})
              </h3>

              {result.findings.length === 0 ? (
                <div className="no-findings">
                  <CheckCircle size={20} />
                  No warning signs detected by the current checks.
                </div>
              ) : (
                <div className="findings-list">
                  {result.findings.map((finding, index) => (
                    <div className="finding-card" key={index}>
                      <div className="finding-top">
                        <h4>{formatCategory(finding.category)}</h4>
                        <span
                          className="severity-badge"
                          style={{
                            color: getRiskColor(finding.severity),
                            borderColor: getRiskColor(finding.severity)
                          }}
                        >
                          {finding.severity.toUpperCase()}
                        </span>
                      </div>

                      <p>{finding.explanation}</p>

                      <div className="evidence-text">
                        <strong>Evidence:</strong> "{finding.evidence}"
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="results-section">
              <h3>
                <ShieldCheck size={19} />
                Safety Recommendations
              </h3>

              <div className="recommendations-list">
                {result.recommendations.map((recommendation, index) => (
                  <div className="recommendation-item" key={index}>
                    <CheckCircle size={17} />
                    <span>{recommendation}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="report-disclaimer">
              <AlertTriangle size={17} />
              This report identifies potential risk indicators. It does not
              independently verify whether a company or internship is genuine.
            </div>
          </section>
        )}

        <div className="analyzer-tip">
          <FileText size={20} />
          <div>
            <h3>What should you check?</h3>
            <p>
              Look for upfront registration fees, requests for OTPs or
              passwords, unrealistic guaranteed placements and pressure
              to act immediately.
            </p>
          </div>
        </div>
      </main>

      <Footer />
    </>
  );
}
