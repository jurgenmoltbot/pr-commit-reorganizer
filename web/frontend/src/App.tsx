import { useState, useEffect, useCallback } from "react";
import { StoryPanel } from "./components/StoryPanel";
import { CodePanel } from "./components/CodePanel";
import { QAPanel } from "./components/QAPanel";
import { PRStory, CodeSection } from "./types";
import { fetchPRStory, fetchStepFocuses } from "./api";
import "./App.css";

function App() {
  const [prNumber, setPrNumber] = useState<number | null>(null);
  const [prInput, setPrInput] = useState("");
  const [repoPath, setRepoPath] = useState(".");
  const [story, setStory] = useState<PRStory | null>(null);
  const [currentStep, setCurrentStep] = useState(0);
  const [currentFocus, setCurrentFocus] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [highlightSections, setHighlightSections] = useState<CodeSection[]>([]);

  // Load story when PR number changes
  async function loadStory() {
    const num = parseInt(prInput);
    if (isNaN(num)) {
      setError("Please enter a valid PR number");
      return;
    }

    setLoading(true);
    setError(null);
    setPrNumber(num);

    try {
      const data = await fetchPRStory(num, repoPath);
      setStory(data);
      setCurrentStep(0);
      setCurrentFocus(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load PR");
      setStory(null);
    } finally {
      setLoading(false);
    }
  }

  // Load focuses for current step
  async function loadFocuses() {
    if (!prNumber || !story) return;
    
    const step = story.steps[currentStep];
    if (step.focuses && step.focuses.length > 0) return; // Already loaded

    try {
      const focuses = await fetchStepFocuses(prNumber, currentStep, repoPath);
      setStory((prev) => {
        if (!prev) return prev;
        const newSteps = [...prev.steps];
        newSteps[currentStep] = { ...newSteps[currentStep], focuses };
        return { ...prev, steps: newSteps };
      });
    } catch (err) {
      console.error("Failed to load focuses:", err);
    }
  }

  // Load focuses when step changes
  useEffect(() => {
    if (story && prNumber) {
      loadFocuses();
    }
  }, [currentStep, story, prNumber]);

  // Keyboard navigation
  useEffect(() => {
    function handleKeyDown(e: KeyboardEvent) {
      if (!story) return;
      
      // Ignore if typing in input
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) {
        return;
      }

      switch (e.key) {
        case "ArrowLeft":
          if (currentStep > 0) {
            setCurrentStep((s) => s - 1);
            setCurrentFocus(null);
          }
          break;
        case "ArrowRight":
          if (currentStep < story.steps.length - 1) {
            setCurrentStep((s) => s + 1);
            setCurrentFocus(null);
          }
          break;
        case "0":
          setCurrentFocus(null);
          break;
        case "1":
        case "2":
        case "3":
        case "4":
        case "5":
        case "6":
        case "7":
        case "8":
        case "9":
          const focusIdx = parseInt(e.key) - 1;
          const step = story.steps[currentStep];
          if (step.focuses && focusIdx < step.focuses.length) {
            setCurrentFocus(focusIdx);
          }
          break;
      }
    }

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [story, currentStep]);

  const step = story?.steps[currentStep] ?? null;
  const focus = currentFocus !== null && step?.focuses?.[currentFocus] ? step.focuses[currentFocus] : null;

  return (
    <div className="app">
      <header className="app-header">
        <h1>🔍 PR Story Explorer</h1>
        <div className="pr-input">
          <label>
            PR #
            <input
              type="text"
              value={prInput}
              onChange={(e) => setPrInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && loadStory()}
              placeholder="123"
            />
          </label>
          <label>
            Repo Path
            <input
              type="text"
              value={repoPath}
              onChange={(e) => setRepoPath(e.target.value)}
              placeholder="/path/to/repo"
            />
          </label>
          <button onClick={loadStory} disabled={loading}>
            {loading ? "Loading..." : "Explore"}
          </button>
        </div>
        {error && <div className="error">{error}</div>}
      </header>

      <main className="app-main">
        <StoryPanel
          story={story}
          currentStep={currentStep}
          currentFocus={currentFocus}
          onStepChange={setCurrentStep}
          onFocusChange={setCurrentFocus}
          loading={loading}
        />

        <CodePanel
          step={step}
          focus={focus}
          highlightSections={highlightSections}
        />

        <QAPanel
          prNumber={prNumber}
          stepIndex={currentStep}
          focusIndex={currentFocus}
          repoPath={repoPath}
          onHighlightSections={setHighlightSections}
        />
      </main>
    </div>
  );
}

export default App;
