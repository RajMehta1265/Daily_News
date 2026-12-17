import Link from "next/link";
import { CopyCodeBlock } from "@/components/CopyCodeBlock";
import { GazetteShell } from "@/components/GazetteShell";
import { formatEditionDate, getEdition } from "@/lib/edition";

export default async function NewTechPage({
  searchParams,
}: {
  searchParams: Promise<{ date?: string }>;
}) {
  const { date } = await searchParams;
  const { edition, availableDates } = getEdition(date);
  const formattedDate = formatEditionDate(edition.date);

  return (
    <GazetteShell
      edition={edition}
      formattedDate={formattedDate}
      availableDates={availableDates}
      activePage="new-tech"
      basePath="/new-tech"
    >
      <div className="page-head">
        <h1>New Tech &amp; Automation Code</h1>
        <span>Page 3 of 3</span>
      </div>
      <p className="page-lede">
        Newly trending libraries, CLI utilities, and developer tools—each paired with a
        copy-ready code implementation to automate real engineering work.
      </p>

      <div className="code-grid">
        {edition.newTechAndCode.map((tool) => (
          <article className="code-card" key={tool.id}>
            <p className="slug">
              <span className="impact" style={{ color: "var(--crail)" }}>
                {tool.ecosystem}
              </span>
              {tool.verdict && <span className="fit-pill">{tool.verdict}</span>}
              {tool.ignosisFit && <span className="when">{tool.ignosisFit}</span>}
              <span className="when">· {tool.starsOrVersion}</span>
            </p>
            <h3>
              <a href={tool.sourceUrl} target="_blank" rel="noreferrer">
                {tool.name}
              </a>
            </h3>
            <p className="deck">{tool.tagline}</p>
            <p className="next">
              <span>Automation Use Case</span>
              {tool.automationUseCase}
            </p>
            <CopyCodeBlock
              language={tool.language}
              installCommand={tool.installCommand}
              code={tool.codeSnippet}
            />
          </article>
        ))}
      </div>

      <Link className="turn" href={`/?date=${edition.date}`}>
        ← Back to page 1: Morning Tech News
      </Link>
    </GazetteShell>
  );
}
