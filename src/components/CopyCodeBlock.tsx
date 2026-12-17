"use client";

import { useState } from "react";
import { Check, Copy } from "lucide-react";

interface CopyCodeBlockProps {
  language: string;
  code: string;
  installCommand?: string;
}

export function CopyCodeBlock({ language, code, installCommand }: CopyCodeBlockProps) {
  const [copiedCode, setCopiedCode] = useState(false);
  const [copiedInstall, setCopiedInstall] = useState(false);

  async function handleCopy(text: string, which: "code" | "install") {
    try {
      await navigator.clipboard.writeText(text);
      if (which === "code") {
        setCopiedCode(true);
        setTimeout(() => setCopiedCode(false), 1800);
      } else {
        setCopiedInstall(true);
        setTimeout(() => setCopiedInstall(false), 1800);
      }
    } catch {
      // Clipboard API may be unavailable in non-HTTPS contexts
    }
  }

  return (
    <div>
      {installCommand && (
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: 8,
            background: "var(--wash)",
            border: "1px solid var(--hair)",
            borderRadius: 4,
            padding: "6px 10px",
            marginTop: 10,
            fontFamily: "var(--font-mono), monospace",
            fontSize: 13,
          }}
        >
          <span style={{ overflowX: "auto", whiteSpace: "nowrap" }}>$ {installCommand}</span>
          <button
            type="button"
            onClick={() => handleCopy(installCommand, "install")}
            className="copy-btn"
            style={{ color: "var(--ink)", borderColor: "var(--hair)", flexShrink: 0 }}
          >
            {copiedInstall ? "Copied" : "Copy"}
          </button>
        </div>
      )}

      <div className="code-box">
        <div className="code-box-head">
          <span>{language}</span>
          <button
            type="button"
            onClick={() => handleCopy(code, "code")}
            className="copy-btn"
            style={{ display: "inline-flex", alignItems: "center", gap: 5 }}
          >
            {copiedCode ? <Check size={13} /> : <Copy size={13} />}
            {copiedCode ? "Copied" : "Copy code"}
          </button>
        </div>
        <pre>
          <code>{code}</code>
        </pre>
      </div>
    </div>
  );
}
