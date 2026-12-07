
import { useRef, useState } from "react";
import {
  Upload,
  FileText,
  X,
  Loader2,
  AlertTriangle,
  ShieldCheck,
  ShieldAlert,
} from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import { analyzeDocument } from "../services/api";

interface Finding {
  category: string;
  severity: string;
  evidence: string;
  explanation: string;
}

interface AnalysisResult {
  status: string;
  analysis_type?: string;
  risk_score?: number | null;
  risk_level?: string;
  summary?: string;
  findings?: Finding[];
  recommendations?: string[];
  filename?: string;
  extraction?: {
    method?: string;
    character_count?: number;
    analyzed_character_count?: number;
    ocr_pages?: number;
    truncated?: boolean;
  };
  detail?: string;
}

function DocumentAnalyzer() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [claimedCompany, setClaimedCompany] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<AnalysisResult | null>(null);

  const selectFile = (selectedFile?: File) => {
    if (!selectedFile) return;

    setError("");
    setResult(null);

    const allowedExtensions = [".pdf", ".jpg", ".jpeg", ".png"];
    const extension = selectedFile.name
      .toLowerCase()
      .slice(selectedFile.name.lastIndexOf("."));

    if (!allowedExtensions.includes(extension)) {
      setError("Only PDF, JPG and PNG files are supported.");
      return;
    }

    if (selectedFile.size > 8 * 1024 * 1024) {
      setError("File size must not exceed 8 MB.");
      return;
    }

    setFile(selectedFile);
  };

  const handleAnalyze = async () => {
    if (!file) {
      setError("Please select a document first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = await analyzeDocument(file, claimedCompany);
      setResult(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Document analysis failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const riskColor = (level?: string) => {
    switch (level?.toLowerCase()) {
      case "critical":
      case "high":
        return "#ef4444";
      case "medium":
        return "#f59e0b";
      case "low":
        return "#22c55e";
      default:
        return "#94a3b8";
    }
  };

  return (
    <>
      <Navbar />

      <main className="analyzer-page">
        <section className="analyzer-container">
          <div className="analyzer-heading">
            <span className="section-tag">DOCUMENT ANALYSIS</span>
            <h1>Verify an Internship or Job Offer</h1>
            <p>
              Upload an offer letter, internship document or recruiter
              communication. INTRUST will extract available text and identify
              potential warning signs.
            </p>
          </div>

          <div className="analyzer-card">
            <label className="form-label">Claimed company name (optional)</label>
            <input
              className="analyzer-input"
              type="text"
              placeholder="Example: Google"
              value={claimedCompany}
              onChange={(event) => setClaimedCompany(event.target.value)}
            />

            <label className="form-label">Upload your document</label>

            <div
              className="document-upload-area"
              onClick={() => fileInputRef.current?.click()}
              onDragOver={(event) => event.preventDefault()}
              onDrop={(event) => {
                event.preventDefault();
                selectFile(event.dataTransfer.files[0]);
              }}
              role="button"
              tabIndex={0}
              onKeyDown={(event) => {
                if (event.key === "Enter" || event.key === " ") {
                  fileInputRef.current?.click();
                }
              }}
            >
              <Upload size={36} />
              <h3>Drag and drop your document here</h3>
              <p>or click to browse files</p>
              <p>Supported formats: PDF, JPG, PNG · Maximum 8 MB</p>
            </div>

            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
              hidden
              onChange={(event) => selectFile(event.target.files?.[0])}
            />

            {file && (
              <div className="selected-document">
                <FileText size={25} />
                <div>
                  <strong>{file.name}</strong>
                  <span>{(file.size / 1024 / 1024).toFixed(2)} MB</span>
                </div>
                <button
                  type="button"
                  className="remove-document"
                  onClick={() => {
                    setFile(null);
                    setResult(null);
                    if (fileInputRef.current) {
                      fileInputRef.current.value = "";
                    }
                  }}
                  aria-label="Remove document"
                >
                  <X size={20} />
                </button>
              </div>
            )}

            {error && (
              <div className="analyzer-error">
                <AlertTriangle size={18} />
                {error}
              </div>
            )}

            <button
              type="button"
              className="analyze-button"
              onClick={handleAnalyze}
              disabled={!file || loading}
            >
              {loading ? (
                <>
                  <Loader2 className="spin" size={18} />
                  Analyzing document...
                </>
              ) : (
                "Analyze Document"
              )}
            </button>
          </div>

          {result && (
            <section className="analysis-result">
              <h2>Analysis Report</h2>

              {result.status !== "success" ? (
                <div className="analyzer-error">
                  <AlertTriangle size={20} />
                  {result.summary ||
                    result.detail ||
                    "The document could not be analyzed reliably."}
                </div>
              ) : (
                <>
                  <div className="result-score-card">
                    <div>
                      <span>Risk score</span>
                      <h2 style={{ color: riskColor(result.risk_level) }}>
                        {result.risk_score ?? "Unknown"}
                        {result.risk_score !== null &&
                          result.risk_score !== undefined &&
                          "/100"}
                      </h2>
                      <strong style={{ color: riskColor(result.risk_level) }}>
                        {(result.risk_level || "Unknown").toUpperCase()}
                      </strong>
                    </div>
                    {result.risk_level === "low" ? (
                      <ShieldCheck size={42} color="#22c55e" />
                    ) : (
                      <ShieldAlert size={42} color={riskColor(result.risk_level)} />
                    )}
                  </div>

                  <p className="result-summary">
                    {result.summary || "Analysis completed."}
                  </p>

                  {result.extraction && (
                    <div className="extraction-details">
                      <h3>Document extraction</h3>
                      <p>File: {result.filename || file?.name}</p>
                      <p>Method: {result.extraction.method || "Unknown"}</p>
                      <p>
                        Characters extracted:{" "}
                        {result.extraction.character_count ?? "Unknown"}
                      </p>
                      <p>
                        OCR pages: {result.extraction.ocr_pages ?? 0}
                      </p>
                      {result.extraction.truncated && (
                        <p>Note: Extracted text was truncated for analysis.</p>
                      )}
                    </div>
                  )}

                  <h3>Findings</h3>
                  {result.findings?.length ? (
                    result.findings.map((finding, index) => (
                      <div className="finding-card" key={index}>
                        <div className="finding-header">
                          <strong>{finding.category.replaceAll("_", " ")}</strong>
                          <span style={{ color: riskColor(finding.severity) }}>
                            {finding.severity.toUpperCase()}
                          </span>
                        </div>
                        <p>{finding.explanation}</p>
                        {finding.evidence && (
                          <blockquote>{finding.evidence}</blockquote>
                        )}
                      </div>
                    ))
                  ) : (
                    <p>No specific warning indicators were detected.</p>
                  )}

                  <h3>Recommendations</h3>
                  <ul className="recommendation-list">
                    {result.recommendations?.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>

                  <p className="analysis-disclaimer">
                    This report identifies potential risk indicators. It does
                    not guarantee that an offer is genuine or fraudulent.
                    Independently verify the employer and recruiter before
                    sharing information or making payments.
                  </p>
                </>
              )}
            </section>
          )}
        </section>
      </main>

      <Footer />
    </>
  );
}

export default DocumentAnalyzer;
