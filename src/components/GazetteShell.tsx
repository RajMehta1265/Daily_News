"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import type { ReactNode } from "react";
import type { MorningEdition } from "@/lib/edition";

interface GazetteShellProps {
  edition: MorningEdition;
  formattedDate: string;
  availableDates: string[];
  activePage: "news" | "voice-ai" | "new-tech";
  basePath: "/" | "/voice-ai" | "/new-tech";
  children: ReactNode;
}

export function GazetteShell({
  edition,
  formattedDate,
  availableDates,
  activePage,
  basePath,
  children,
}: GazetteShellProps) {
  const router = useRouter();
  const dateQuery = `?date=${edition.date}`;
  const voiceCount = edition.voiceAI.india.length + edition.voiceAI.global.length;

  return (
    <div className="wrap">
      <header className="mast">
        <div className="masthead">
          <p className="ear">
            <b>No. {edition.editionNumber}</b>
            {edition.techNews.length} tech stories in the brief
          </p>
          <h1 className="nameplate">
            <Link href={`/${dateQuery}`}>The Morning Tech Gazette</Link>
          </h1>
          <p className="ear right">
            <b>07:00 IST</b>
            {voiceCount} Voice AI · {edition.newTechAndCode.length} tools &amp; code
          </p>
        </div>

        <div className="dateline">
          <div>
            <strong>{formattedDate}</strong>
            <span> · Tech news, Voice AI (India &amp; World), and automation code</span>
          </div>
          {availableDates.length > 0 && (
            <label style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
              <span>Edition:</span>
              <select
                aria-label="Select edition date"
                value={edition.date}
                onChange={(e) => router.push(`${basePath}?date=${e.target.value}`)}
                style={{
                  background: "var(--wash)",
                  border: "1px solid var(--hair)",
                  padding: "2px 8px",
                  borderRadius: 3,
                  color: "var(--ink)",
                  fontSize: 13,
                }}
              >
                {availableDates.map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
                ))}
              </select>
            </label>
          )}
        </div>
      </header>

      <nav className="tabs" aria-label="Pages of this edition">
        <Link
          href={`/${dateQuery}`}
          aria-current={activePage === "news" ? "page" : undefined}
        >
          <span>1</span>Tech News
        </Link>
        <Link
          href={`/voice-ai${dateQuery}`}
          aria-current={activePage === "voice-ai" ? "page" : undefined}
        >
          <span>2</span>Voice AI (India &amp; World)
        </Link>
        <Link
          href={`/new-tech${dateQuery}`}
          aria-current={activePage === "new-tech" ? "page" : undefined}
        >
          <span>3</span>New Tech &amp; Automation Code
        </Link>
      </nav>

      <main id="main">{children}</main>

      <footer>
        Edition #{edition.editionNumber} for {edition.date} · Automated daily at 07:00 AM IST via
        Python + GitHub Actions.
      </footer>
    </div>
  );
}
