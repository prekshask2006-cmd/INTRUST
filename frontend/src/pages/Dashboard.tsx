
import {
  FileText,
  Link as LinkIcon,
  Upload,
  History,
  ShieldCheck,
  ArrowRight,
  Clock,
} from "lucide-react";
import { Link } from "react-router-dom";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

const tools = [
  {
    title: "Text Analyzer",
    description:
      "Check internship offers, job messages and recruiter communications for suspicious language.",
    icon: FileText,
    path: "/analyze/text",
    available: true,
    label: "Analyze Text",
  },
  {
    title: "URL Analyzer",
    description:
      "Inspect suspicious internship application links and identify potentially unsafe URLs.",
    icon: LinkIcon,
    path: "/analyze/url",
    available: false,
    label: "Coming Soon",
  },
  {
    title: "Document Analyzer",
    description:
      "Upload PDF, JPG or PNG offer letters and certificates for text extraction and risk analysis.",
    icon: Upload,
    path: "/analyze/document",
    available: true,
    label: "Upload Document",
  },
  {
    title: "Analysis History",
    description:
      "Review your previous analysis reports and keep track of detected warning signs.",
    icon: History,
    path: "/history",
    available: false,
    label: "Coming Soon",
  },
];

export default function Dashboard() {
  return (
    <>
      <Navbar />

      <main
        style={{
          minHeight: "75vh",
          padding: "55px 6%",
          background: "#f8fafc",
          color: "#0f172a",
        }}
      >
        <div style={{ maxWidth: "1150px", margin: "0 auto" }}>
          <div style={{ marginBottom: "35px" }}>
            <span
              style={{
                color: "#15803d",
                fontWeight: 700,
                fontSize: "13px",
                letterSpacing: "1.5px",
              }}
            >
              INTRUST SECURITY CENTER
            </span>

            <h1 style={{ fontSize: "34px", margin: "12px 0" }}>
              Welcome to INTRUST Dashboard
            </h1>

            <p
              style={{
                color: "#64748b",
                fontSize: "16px",
                maxWidth: "700px",
                lineHeight: 1.7,
              }}
            >
              Analyze internship and job offers, inspect suspicious links,
              and identify potential recruitment scams before sharing
              personal information or making payments.
            </p>
          </div>

          <div
            style={{
              background: "#052e2b",
              color: "white",
              padding: "25px",
              borderRadius: "16px",
              marginBottom: "35px",
              display: "flex",
              alignItems: "center",
              gap: "18px",
            }}
          >
            <ShieldCheck size={42} color="#4ade80" />

            <div>
              <h2 style={{ margin: "0 0 7px", fontSize: "20px" }}>
                Stay safe from fake internship offers
              </h2>
              <p style={{ margin: 0, color: "#d1fae5", lineHeight: 1.6 }}>
                Use evidence-based checks to identify suspicious recruitment
                messages and documents.
              </p>
            </div>
          </div>

          <div style={{ marginBottom: "22px" }}>
            <h2 style={{ fontSize: "23px", marginBottom: "7px" }}>
              Choose an Analysis Tool
            </h2>
            <p style={{ color: "#64748b", margin: 0 }}>
              Select the type of content you want INTRUST to analyze.
            </p>
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(245px, 1fr))",
              gap: "20px",
            }}
          >
            {tools.map((tool) => {
              const Icon = tool.icon;

              const card = (
                <div
                  style={{
                    height: "100%",
                    minHeight: "225px",
                    boxSizing: "border-box",
                    background: "white",
                    border: "1px solid #e2e8f0",
                    borderRadius: "14px",
                    padding: "24px",
                    display: "flex",
                    flexDirection: "column",
                    transition: "box-shadow 0.2s",
                    opacity: tool.available ? 1 : 0.72,
                  }}
                >
                  <div
                    style={{
                      width: "48px",
                      height: "48px",
                      borderRadius: "12px",
                      background: "#dcfce7",
                      color: "#15803d",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      marginBottom: "18px",
                    }}
                  >
                    <Icon size={25} />
                  </div>

                  <h3 style={{ fontSize: "19px", margin: "0 0 10px" }}>
                    {tool.title}
                  </h3>

                  <p
                    style={{
                      color: "#64748b",
                      fontSize: "14px",
                      lineHeight: 1.6,
                      margin: "0 0 20px",
                      flex: 1,
                    }}
                  >
                    {tool.description}
                  </p>

                  <div
                    style={{
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "space-between",
                      color: tool.available ? "#15803d" : "#64748b",
                      fontWeight: 700,
                      fontSize: "14px",
                    }}
                  >
                    {tool.label}
                    {tool.available ? (
                      <ArrowRight size={18} />
                    ) : (
                      <Clock size={18} />
                    )}
                  </div>
                </div>
              );

              return tool.available ? (
                <Link
                  key={tool.title}
                  to={tool.path}
                  style={{ textDecoration: "none", color: "inherit" }}
                >
                  {card}
                </Link>
              ) : (
                <div key={tool.title}>{card}</div>
              );
            })}
          </div>

          <div
            style={{
              marginTop: "35px",
              padding: "18px",
              background: "#eff6ff",
              border: "1px solid #bfdbfe",
              borderRadius: "12px",
              color: "#1e40af",
              fontSize: "14px",
              lineHeight: 1.6,
            }}
          >
            <strong>Important:</strong> INTRUST identifies potential risk
            indicators. A low-risk result does not guarantee that an offer
            or company is genuine. Always verify recruiters independently.
          </div>
        </div>
      </main>

      <Footer />
    </>
  );
}
