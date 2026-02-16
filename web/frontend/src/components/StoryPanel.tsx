import { PRStory, ProgressiveStep, DiffFocus } from "../types";

interface StoryPanelProps {
  story: PRStory | null;
  currentStep: number;
  currentFocus: number | null;
  onStepChange: (step: number) => void;
  onFocusChange: (focus: number | null) => void;
  loading: boolean;
}

export function StoryPanel({
  story,
  currentStep,
  currentFocus,
  onStepChange,
  onFocusChange,
  loading,
}: StoryPanelProps) {
  if (loading) {
    return (
      <div className="story-panel loading">
        <div className="loader">Generating story...</div>
      </div>
    );
  }

  if (!story) {
    return (
      <div className="story-panel empty">
        <p>Enter a PR number above to start exploring.</p>
      </div>
    );
  }

  const step = story.steps[currentStep];
  const focus = currentFocus !== null && step?.focuses?.[currentFocus];

  return (
    <div className="story-panel">
      <header className="story-header">
        <h2>PR #{story.pr_number}: {story.pr_title}</h2>
        <p className="pr-summary">{story.pr_summary}</p>
      </header>

      <nav className="step-nav">
        <button 
          onClick={() => onStepChange(currentStep - 1)}
          disabled={currentStep === 0}
        >
          ← Previous
        </button>
        <span className="step-indicator">
          Step {currentStep + 1} of {story.steps.length}
        </span>
        <button 
          onClick={() => onStepChange(currentStep + 1)}
          disabled={currentStep >= story.steps.length - 1}
        >
          Next →
        </button>
      </nav>

      {step && (
        <article className="step-content">
          <h3 className="step-title">
            <span className="step-number">Step {step.order}</span>
            {step.title}
          </h3>

          <div className="narrative">
            {focus ? (
              <>
                <h4 className="focus-title">
                  📍 Focus {currentFocus! + 1}: {focus.title}
                </h4>
                <p>{focus.narrative}</p>
              </>
            ) : (
              <p>{step.narrative}</p>
            )}
          </div>

          {step.explanation && !focus && (
            <div className="explanation">
              <strong>Why this matters:</strong>
              <p>{step.explanation}</p>
            </div>
          )}

          <div className="files-changed">
            <strong>Files affected:</strong>
            <ul>
              {step.files.map((f, i) => (
                <li key={i}>{f}</li>
              ))}
            </ul>
          </div>

          {step.focuses && step.focuses.length > 0 && (
            <div className="focus-nav">
              <strong>Progressive Focus:</strong>
              <div className="focus-buttons">
                <button
                  className={currentFocus === null ? "active" : ""}
                  onClick={() => onFocusChange(null)}
                >
                  Overview
                </button>
                {step.focuses.map((f, i) => (
                  <button
                    key={i}
                    className={currentFocus === i ? "active" : ""}
                    onClick={() => onFocusChange(i)}
                  >
                    Focus {i + 1}
                  </button>
                ))}
              </div>
            </div>
          )}
        </article>
      )}

      <footer className="keyboard-hints">
        <span>Keyboard: <kbd>←</kbd> <kbd>→</kbd> steps | <kbd>1</kbd>-<kbd>9</kbd> focus | <kbd>?</kbd> Q&A</span>
      </footer>
    </div>
  );
}
