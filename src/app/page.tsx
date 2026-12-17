import Link from "next/link";
import { GazetteShell } from "@/components/GazetteShell";
import { formatEditionDate, getEdition } from "@/lib/edition";

export default async function TechNewsPage({
  searchParams,
}: {
  searchParams: Promise<{ date?: string }>;
}) {
  const { date } = await searchParams;
  const { edition, availableDates } = getEdition(date);
  const formattedDate = formatEditionDate(edition.date);

  const leadStory = edition.techNews.find((s) => s.isLead) ?? edition.techNews[0];
  const otherStories = edition.techNews.filter((s) => s.id !== leadStory?.id);

  return (
    <GazetteShell
      edition={edition}
      formattedDate={formattedDate}
      availableDates={availableDates}
      activePage="news"
      basePath="/"
    >
      <section className="weather" aria-label="The morning at a glance">
        <p className="weather-line">{edition.weatherLine}</p>
      </section>

      {leadStory && (
        <div className="front">
          <article className={`story lead impact-${leadStory.impact}`} id={leadStory.id}>
            <p className="slug">
              <span className="impact">{leadStory.category}</span>
              {leadStory.ignosisFit && <span className="fit-pill">{leadStory.ignosisFit}</span>}
              <span className="when">{leadStory.source}</span>
            </p>
            <h2>
              <a href={leadStory.url} target="_blank" rel="noreferrer">
                {leadStory.title}
              </a>
            </h2>
            <p className="deck">{leadStory.deck}</p>
            <div className="body">
              <p>{leadStory.summary}</p>
            </div>
            <p className="next">
              <span>What to do next</span>
              {leadStory.takeaway}
            </p>
          </article>

          <aside className="minute" aria-labelledby="minute-h">
            <h2 id="minute-h">In one minute</h2>
            <ol>
              {edition.techNews.map((item) => (
                <li key={item.id}>
                  <a href={`#${item.id}`}>{item.title}</a>
                </li>
              ))}
            </ol>
          </aside>
        </div>
      )}

      {otherStories.length > 0 && (
        <section className="band" aria-label="More tech stories">
          <div className="stories">
            {otherStories.map((story) => (
              <article
                className={`story impact-${story.impact}`}
                id={story.id}
                key={story.id}
              >
                <p className="slug">
                  <span className="impact">{story.category}</span>
                  {story.ignosisFit && <span className="fit-pill">{story.ignosisFit}</span>}
                  <span className="when">{story.source}</span>
                </p>
                <h3>
                  <a href={story.url} target="_blank" rel="noreferrer">
                    {story.title}
                  </a>
                </h3>
                <p className="deck">{story.deck}</p>
                <div className="body">
                  <p>{story.summary}</p>
                </div>
                <p className="next">
                  <span>Takeaway</span>
                  {story.takeaway}
                </p>
              </article>
            ))}
          </div>
        </section>
      )}

      {edition.numbers.length > 0 && (
        <section className="band" aria-labelledby="numbers-h">
          <h2 id="numbers-h">The morning in numbers</h2>
          <div className="numbers">
            {edition.numbers.map((stat, idx) => (
              <div className="figure" key={idx}>
                <b>{stat.value}</b>
                <span>{stat.label}</span>
              </div>
            ))}
          </div>
        </section>
      )}

      <Link className="turn" href={`/voice-ai?date=${edition.date}`}>
        Turn to page 2: Voice AI across India &amp; the World →
      </Link>
    </GazetteShell>
  );
}
