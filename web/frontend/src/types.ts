export interface DiffFocus {
  order: number;
  title: string;
  narrative: string;
  file_path: string;
  start_line: number;
  end_line: number;
  highlight_lines: number[];
}

export interface ProgressiveStep {
  order: number;
  title: string;
  overview: string;
  narrative: string;
  explanation: string;
  focuses: DiffFocus[];
  diff: string;
  context: string;
  files: string[];
}

export interface PRStory {
  pr_number: number;
  pr_title: string;
  pr_summary: string;
  steps: ProgressiveStep[];
}

export interface CodeSection {
  file_path: string;
  start_line: number;
  end_line: number;
  highlight_lines: number[];
  annotation: string;
}

export interface QAMessage {
  role: "user" | "assistant";
  content: string;
  relevant_sections?: CodeSection[];
}
