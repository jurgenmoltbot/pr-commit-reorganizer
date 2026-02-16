import Editor from "@monaco-editor/react";
import { useEffect, useState } from "react";
import { ProgressiveStep, DiffFocus, CodeSection } from "../types";

interface CodePanelProps {
  step: ProgressiveStep | null;
  focus: DiffFocus | null;
  highlightSections: CodeSection[];
}

export function CodePanel({ step, focus, highlightSections }: CodePanelProps) {
  const [editorContent, setEditorContent] = useState("");
  const [language, setLanguage] = useState("diff");
  const [decorations, setDecorations] = useState<string[]>([]);

  useEffect(() => {
    if (!step) {
      setEditorContent("// Select a PR to view code changes");
      return;
    }

    if (focus) {
      // Show focused code section
      const content = extractFocusedCode(step.diff, focus);
      setEditorContent(content);
      setLanguage("diff");
    } else {
      // Show full diff
      setEditorContent(step.diff || step.context || "// No diff available");
      setLanguage("diff");
    }
  }, [step, focus]);

  function extractFocusedCode(diff: string, focus: DiffFocus): string {
    // For now, return the full diff - a smarter version would extract only relevant lines
    // TODO: Implement proper line-range extraction
    const lines = diff.split("\n");
    const header = `// Focused on: ${focus.file_path} (lines ${focus.start_line}-${focus.end_line})\n`;
    return header + diff;
  }

  function handleEditorDidMount(editor: any, monaco: any) {
    // Add highlight decorations for focused lines
    if (focus && focus.highlight_lines.length > 0) {
      const newDecorations = focus.highlight_lines.map((line) => ({
        range: new monaco.Range(line, 1, line, 1),
        options: {
          isWholeLine: true,
          className: "highlight-line",
          glyphMarginClassName: "highlight-glyph",
        },
      }));
      
      const ids = editor.deltaDecorations([], newDecorations);
      setDecorations(ids);
    }

    // Add highlights from Q&A relevant sections
    if (highlightSections.length > 0) {
      const qaDecorations = highlightSections.flatMap((section) =>
        section.highlight_lines.map((line) => ({
          range: new monaco.Range(line, 1, line, 1),
          options: {
            isWholeLine: true,
            className: "qa-highlight-line",
            glyphMarginHoverMessage: { value: section.annotation },
          },
        }))
      );

      editor.deltaDecorations(decorations, [...decorations, ...qaDecorations.map((d, i) => d)]);
    }
  }

  return (
    <div className="code-panel">
      <header className="code-header">
        <h3>
          {focus ? (
            <>📍 {focus.file_path} (lines {focus.start_line}-{focus.end_line})</>
          ) : step ? (
            <>📝 {step.files.join(", ") || "Diff"}</>
          ) : (
            "Code View"
          )}
        </h3>
      </header>

      <div className="editor-container">
        <Editor
          height="100%"
          defaultLanguage={language}
          language={language}
          value={editorContent}
          theme="vs-dark"
          options={{
            readOnly: true,
            minimap: { enabled: false },
            lineNumbers: "on",
            scrollBeyondLastLine: false,
            wordWrap: "on",
            fontSize: 14,
            glyphMargin: true,
          }}
          onMount={handleEditorDidMount}
        />
      </div>
    </div>
  );
}
