import fs from "node:fs";
import path from "node:path";

export interface NumberStat {
  value: string;
  label: string;
}

export interface TechStory {
  id: string;
  title: string;
  deck: string;
  summary: string;
  takeaway: string;
  category: string;
  ignosisFit?: string;
  impact: "ops" | "money" | "customer" | "noise";
  source: string;
  url: string;
  isLead?: boolean;
}

export interface VoiceAIItem {
  id: string;
  title: string;
  organization: string;
  summary: string;
  category: string;
  ignosisFit?: string;
  source: string;
  url: string;
}

export interface NewTechItem {
  id: string;
  name: string;
  tagline: string;
  ecosystem: string;
  starsOrVersion: string;
  verdict?: string;
  ignosisFit?: string;
  automationUseCase: string;
  installCommand: string;
  language: string;
  codeSnippet: string;
  sourceUrl: string;
}

export interface MorningEdition {
  editionNumber: number;
  date: string;
  generatedAt: string;
  weatherLine: string;
  numbers: NumberStat[];
  techNews: TechStory[];
  voiceAI: {
    india: VoiceAIItem[];
    global: VoiceAIItem[];
  };
  newTechAndCode: NewTechItem[];
}

const DATA_DIR = path.join(process.cwd(), "data");

export function listEditionDates(): string[] {
  if (!fs.existsSync(DATA_DIR)) return [];
  return fs
    .readdirSync(DATA_DIR)
    .filter((file) => /^\d{4}-\d{2}-\d{2}\.json$/.test(file))
    .map((file) => file.replace(/\.json$/, ""))
    .sort((a, b) => b.localeCompare(a));
}

export function getEdition(requestedDate?: string): {
  edition: MorningEdition;
  availableDates: string[];
} {
  const availableDates = listEditionDates();
  const targetDate =
    requestedDate && availableDates.includes(requestedDate)
      ? requestedDate
      : availableDates[0];

  if (!targetDate) {
    throw new Error("No edition JSON files found in data/");
  }

  const filePath = path.join(DATA_DIR, `${targetDate}.json`);
  const raw = fs.readFileSync(filePath, "utf8");
  const edition = JSON.parse(raw) as MorningEdition;

  return { edition, availableDates };
}

export function formatEditionDate(dateStr: string): string {
  const [y, m, d] = dateStr.split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d));
  return new Intl.DateTimeFormat("en-IN", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  }).format(dt);
}
