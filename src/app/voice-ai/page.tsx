import Link from "next/link";
import { GazetteShell } from "@/components/GazetteShell";
import { formatEditionDate, getEdition } from "@/lib/edition";

export default async function VoiceAIPage({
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
      activePage="voice-ai"
      basePath="/voice-ai"
    >
      <div className="page-head">
        <h1>Voice AI: India &amp; World</h1>
        <span>Page 2 of 3</span>
      </div>
      <p className="page-lede">
        What is shipping in conversational voice, Indic speech models, telephony, and
        low-latency audio—split between India and global ecosystems.
      </p>

      <div className="lanes">
        <section className="lane lane-india" aria-labelledby="india-h">
          <h2 id="india-h">India Voice AI</h2>
          <p className="lane-count">{edition.voiceAI.india.length} dispatches</p>
          {edition.voiceAI.india.map((item) => (
            <article className="change" key={item.id}>
              <p className="slug">
                <span className="area">{item.category}</span>
                {item.ignosisFit && <span className="fit-pill">{item.ignosisFit}</span>}
                <span className="for">· {item.organization}</span>
              </p>
              <h3>
                <a href={item.url} target="_blank" rel="noreferrer">
                  {item.title}
                </a>
              </h3>
              <p>{item.summary}</p>
              <p className="when" style={{ fontSize: 13 }}>
                Source: {item.source}
              </p>
            </article>
          ))}
        </section>

        <section className="lane lane-global" aria-labelledby="global-h">
          <h2 id="global-h">Global Voice AI</h2>
          <p className="lane-count">{edition.voiceAI.global.length} dispatches</p>
          {edition.voiceAI.global.map((item) => (
            <article className="change" key={item.id}>
              <p className="slug">
                <span className="area">{item.category}</span>
                {item.ignosisFit && <span className="fit-pill">{item.ignosisFit}</span>}
                <span className="for">· {item.organization}</span>
              </p>
              <h3>
                <a href={item.url} target="_blank" rel="noreferrer">
                  {item.title}
                </a>
              </h3>
              <p>{item.summary}</p>
              <p className="when" style={{ fontSize: 13 }}>
                Source: {item.source}
              </p>
            </article>
          ))}
        </section>
      </div>

      <Link className="turn" href={`/new-tech?date=${edition.date}`}>
        Turn to page 3: New Tech, Libraries &amp; Automation Code →
      </Link>
    </GazetteShell>
  );
}
