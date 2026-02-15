# Next Steps

## What's Been Completed ✅

### Phase 1: MVP (Proof of Concept)
- ✅ Project structure and Python package setup
- ✅ Core data models (PRInfo, CodebaseContext, CommitSuggestion, etc.)
- ✅ GitHub integration via gh CLI
- ✅ Basic codebase analysis (structure, patterns, conventions)
- ✅ Caching system for codebase understanding
- ✅ AI service integration with Claude
- ✅ CLI interface with rich terminal output
- ✅ Complete workflow: cache → analyze → suggest

### Documentation
- ✅ Architecture design document
- ✅ README with usage instructions
- ✅ Demo guide for testing
- ✅ Comprehensive inline code documentation

## What Needs to Be Done

### Immediate Priorities (Week 1)

#### 1. Real-World Testing
**Goal:** Validate the MVP works with actual PRs

- [ ] Test on 5-10 real PRs from various repos
- [ ] Document what works well
- [ ] Document what fails or produces poor results
- [ ] Collect example outputs (good and bad)
- [ ] Identify common failure modes

**Testing checklist:**
- Small PRs (<5 files)
- Medium PRs (5-20 files)
- Large PRs (>20 files)
- Different PR types (feature, bugfix, refactor)
- Different languages (Python, TypeScript, Go, etc.)

#### 2. Bug Fixes and Improvements
Based on testing, likely issues to address:

- [ ] Handle edge cases (empty PRs, merge commits, etc.)
- [ ] Improve diff truncation strategy
- [ ] Better error handling and user-friendly messages
- [ ] Handle repos without README or key files
- [ ] Fix prompt engineering issues based on Claude's responses

#### 3. Prompt Engineering Refinement
- [ ] Review Claude's output quality
- [ ] Adjust prompts for better commit suggestions
- [ ] Add examples to prompts if needed
- [ ] Tune context window usage (balance detail vs tokens)

### Short Term (Weeks 2-3)

#### 4. Enhanced Caching
**Goal:** Make caching smarter and more efficient

- [ ] Implement semantic embeddings for code search
  - Choose embedding model (sentence-transformers default or code-specific)
  - Store embeddings in ChromaDB
  - Query relevant code based on PR changes
  
- [ ] Incremental cache updates
  - Detect changed files since last cache
  - Only re-analyze modified parts
  - Update embeddings incrementally

- [ ] Better freshness detection
  - Compare current commit with cached commit
  - Check for structural changes (new directories, removed files)
  - Auto-refresh if cache is stale (>N days or >M commits)

#### 5. Improve Context Quality
**Goal:** Provide Claude with better information

- [ ] Add file dependency analysis
  - Parse imports/requires
  - Build module dependency graph
  - Include related files in context

- [ ] Better code summarization
  - Use tree-sitter for AST parsing
  - Extract function/class signatures
  - Identify public APIs

- [ ] Smart context selection
  - Use embeddings to find similar code
  - Include test files related to changes
  - Pull in architectural docs if available

### Medium Term (Weeks 4-6)

#### 6. Interactive Mode
**Goal:** Let users refine suggestions before applying

- [ ] Build TUI with textual or rich
  - Display suggested commits
  - Allow reordering
  - Edit commit messages
  - Move files between commits
  - Preview final structure

- [ ] Add validation
  - Check if commits are buildable
  - Warn about potential conflicts
  - Suggest fixes for issues

#### 7. Git Integration
**Goal:** Actually apply the reorganization

- [ ] Generate interactive rebase script
  - Map original commits to new structure
  - Create rebase todo list
  - Handle file moves and edits

- [ ] Create reorganized branch
  - Generate new commits with suggested structure
  - Push to new branch
  - Open new PR or update existing

- [ ] Conflict detection
  - Identify potential merge conflicts
  - Warn user before applying
  - Suggest manual review points

#### 8. Better Output Formats
- [ ] Generate markdown report
  - Save to file for documentation
  - Include before/after comparison
  - Add diagrams showing commit flow

- [ ] HTML output
  - Interactive visualization
  - Collapsible commit details
  - Diff highlighting

- [ ] JSON output
  - For programmatic usage
  - CI/CD integration

### Long Term (Future)

#### 9. Advanced Features
- [ ] Multi-PR analysis
  - Analyze related PRs together
  - Suggest how to split large PRs
  - Identify dependencies between PRs

- [ ] Team conventions learning
  - Learn from accepted PRs
  - Build team-specific patterns
  - Suggest based on past decisions

- [ ] CI/CD Integration
  - GitHub Action for automated analysis
  - PR comments with suggestions
  - Block merge if commits are messy

- [ ] Commit message generation
  - Auto-generate detailed commit messages
  - Include "why" based on context
  - Reference issues/tickets

#### 10. Performance Optimizations
- [ ] Parallel processing
  - Analyze files concurrently
  - Batch embedding generation
  - Cache Claude responses

- [ ] Reduce API costs
  - Smarter context selection (fewer tokens)
  - Cache common analysis results
  - Use cheaper models for simple tasks

- [ ] Local LLM support
  - Option to use local models
  - Reduce dependency on API
  - Privacy-conscious mode

#### 11. Web UI (Optional)
- [ ] Simple web interface
  - Upload PR link
  - Display analysis
  - Interactive editing
  - Export results

- [ ] Team dashboard
  - Track PR quality metrics
  - See common issues
  - Team-wide insights

## Technical Debt to Address

### Code Quality
- [ ] Add comprehensive tests
  - Unit tests for each module
  - Integration tests for full workflow
  - Mock GitHub API for testing
  
- [ ] Add type hints everywhere
  - Use mypy for type checking
  - Add py.typed marker

- [ ] Better error handling
  - Custom exception classes
  - Graceful degradation
  - Helpful error messages

### Documentation
- [ ] API documentation with Sphinx
- [ ] Contributing guide
- [ ] Plugin/extension system docs

### Infrastructure
- [ ] CI/CD pipeline
  - Run tests on PR
  - Lint and format checks
  - Build and publish package

- [ ] Package distribution
  - Publish to PyPI
  - Create homebrew formula
  - Docker image

## Open Questions to Resolve

1. **Embeddings Strategy**
   - Which embedding model? (all-MiniLM-L6-v2 vs code-specific)
   - How to chunk code files?
   - Store per-file or per-function embeddings?

2. **Commit Granularity**
   - How to decide commit boundaries?
   - When to suggest squashing?
   - How to handle WIP commits?

3. **Merge Commits**
   - Ignore them?
   - Treat specially?
   - Suggest rebasing instead?

4. **Large PRs**
   - Set a max size? (100 files?)
   - Suggest splitting instead of reorganizing?
   - How to handle monorepo PRs?

5. **Generated Code**
   - How to identify generated files?
   - Skip them in analysis?
   - Separate commit for generated code?

6. **Validation**
   - How to ensure commits are buildable?
   - Run tests between commits?
   - Static analysis?

## Success Metrics

Track these to measure progress:

1. **Adoption Metrics**
   - How many repos cached?
   - How many PRs analyzed?
   - How often do users apply suggestions?

2. **Quality Metrics**
   - User satisfaction (surveys)
   - Suggestion acceptance rate
   - Time saved in code review

3. **Performance Metrics**
   - Cache build time
   - PR analysis time
   - Token usage (cost)

## Resources Needed

- **API Credits:** Anthropic API usage (estimate $10-50/month for testing)
- **Compute:** None (runs locally)
- **Data:** None (caches locally)
- **Time:** Estimated 20-40 hours for phases 2-3

## Getting Started with Next Phase

To begin working on next priorities:

1. **Test the MVP:**
   ```bash
   cd ~/projects/pr-commit-reorganizer
   source venv/bin/activate
   # Follow DEMO.md to test on real PRs
   ```

2. **Document findings:**
   - Create `test-results.md`
   - Note successes and failures
   - Screenshot interesting outputs

3. **Pick next feature:**
   - Choose from immediate priorities
   - Create feature branch
   - Update this document as you go

4. **Iterate:**
   - Build → Test → Learn → Improve
   - Don't over-engineer
   - Get feedback early

## Questions for User

Before proceeding, consider:

1. Which features are most important to you?
2. What repos/PRs should we test on?
3. Is API cost a concern? (affects caching strategy)
4. Do you want web UI or CLI is enough?
5. Should this be a team tool or personal tool?

---

**Current Status:** MVP complete, ready for testing and iteration.

**Next Action:** Test on real PRs and gather feedback.
