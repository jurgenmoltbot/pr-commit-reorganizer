import { PRStory, DiffFocus, QAMessage, CodeSection } from "./types";

const API_BASE = "http://localhost:8000/api";

export async function fetchPRStory(prNumber: number, repoPath: string = "."): Promise<PRStory> {
  const response = await fetch(`${API_BASE}/pr/${prNumber}/story?repo_path=${encodeURIComponent(repoPath)}`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error(`Failed to fetch story: ${response.statusText}`);
  }
  return response.json();
}

export async function fetchStepFocuses(
  prNumber: number, 
  stepIndex: number,
  repoPath: string = "."
): Promise<DiffFocus[]> {
  const response = await fetch(
    `${API_BASE}/pr/${prNumber}/step/${stepIndex}/focuses?repo_path=${encodeURIComponent(repoPath)}`,
    { method: "POST" }
  );
  if (!response.ok) {
    throw new Error(`Failed to fetch focuses: ${response.statusText}`);
  }
  const data = await response.json();
  return data.focuses;
}

export async function askQuestion(
  question: string,
  prNumber: number,
  stepIndex: number,
  focusIndex: number | null,
  conversationHistory: QAMessage[],
  repoPath: string = "."
): Promise<{ answer: string; relevant_sections: CodeSection[] }> {
  const response = await fetch(`${API_BASE}/qa?repo_path=${encodeURIComponent(repoPath)}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      pr_number: prNumber,
      step_index: stepIndex,
      focus_index: focusIndex,
      conversation_history: conversationHistory.map(m => ({
        role: m.role,
        content: m.content,
      })),
    }),
  });
  if (!response.ok) {
    throw new Error(`Failed to ask question: ${response.statusText}`);
  }
  return response.json();
}

export async function fetchCodeSection(
  filePath: string,
  startLine: number,
  endLine: number,
  repoPath: string = "."
): Promise<string> {
  const response = await fetch(
    `${API_BASE}/code/${encodeURIComponent(filePath)}?start_line=${startLine}&end_line=${endLine}&repo_path=${encodeURIComponent(repoPath)}`
  );
  if (!response.ok) {
    throw new Error(`Failed to fetch code: ${response.statusText}`);
  }
  const data = await response.json();
  return data.content;
}
