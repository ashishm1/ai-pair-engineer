# AI Pair Engineer

## Overview

AI Pair Engineer is a repository-aware code review assistant that reviews code changes before commit or pull request creation.

Unlike naive AI code review tools that send raw Git diffs directly to an LLM, this project performs symbol-level analysis by combining Git, Tree-sitter, repository search, and LLM-based reasoning.

The goal is to generate more targeted and actionable feedback around design quality, maintainability, testing gaps, and refactoring opportunities while minimizing irrelevant context.

---

## Disclaimer

AI assistance, public documentation, and open-source references were used to accelerate implementation of parser integrations and supporting utilities.

The overall architecture, workflow design, symbol-level review strategy, repository analysis approach, and technology selection were independently designed and implemented by me.

The focus of this project was not building a wrapper around an LLM, but designing a workflow that provides the model with higher-quality context about code changes.

---

## Problem Statement

Most basic AI code review workflows follow a simple pattern:

```text
Git Diff
   ↓
   LLM
   ↓
 Review
```

While simple, this approach has several limitations:

* Reviews entire files even when only a few lines changed.
* Operates on line numbers rather than code structures.
* Lacks awareness of functions, classes, and methods.
* Produces generic recommendations due to insufficient context.
* Often introduces noise by sending large amounts of unrelated code to the model.

Developers typically reason about code at the level of functions, classes, and modules—not arbitrary line ranges.

This project draws inspiration from modern AI coding assistants such as Claude Code and Cursor. The focus was on understanding and implementing some of the core ideas behind these systems—repository awareness, code structure understanding, symbol-level analysis, and contextual reviews—within a simplified, self-contained prototype.

---

## High-Level Architecture

```text
Developer Changes Code
          ↓
       Git Diff
          ↓
     Diff Parser
          ↓
 Changed Line Detection
          ↓
 Tree-sitter Symbol Resolution
          ↓
 Symbol Usage Discovery
          ↓
   AI Review Agent
          ↓
 Review Synthesis Agent
          ↓
 Pull Request Summary
```

---

## Why Tree-sitter?

A Git diff only tells us which lines changed.

Example:

```diff
- if password == user.password:
+ if verify_password(password):
```

The diff identifies the changed line but does not indicate which function or class contains the change.

Tree-sitter solves this problem by providing language-aware parsing.

Workflow:

1. Extract changed line numbers from Git.
2. Parse the source file using Tree-sitter.
3. Identify all functions, classes, and methods in the file.
4. Map changed lines to their enclosing symbols.
5. Review the affected symbol rather than the entire file.

Example:

```text
Changed Line:
25

Tree-sitter Resolves:
login()
```

Instead of reviewing an entire file, the AI now reviews the specific function that contains the change.

### Benefits

* Symbol-level understanding instead of line-level understanding.
* More precise review scope.
* Reduced token consumption.
* Less irrelevant context.
* More accurate maintainability and design recommendations.
* Multi-language support.

### Supported Languages

* Python
* JavaScript
* TypeScript

---

## Why Symbol Usage Discovery?

Reviewing a function in isolation is often insufficient.

Consider a change to:

```python
def reset_password():
```

The implementation may be correct, but the function could be used by multiple components across the repository.

After identifying changed symbols, the system performs symbol usage discovery to locate references throughout the codebase.

Example:

```text
reset_password()
│
├── api/user.py
├── services/auth.py
└── tests/test_auth.py
```

This provides lightweight repository awareness without loading the entire repository into the LLM context window.

### Benefits

* Additional context for reviews.
* Better understanding of downstream usage.
* Improved testing recommendations.
* More informed maintainability feedback.
* Repository awareness without excessive token usage.

---

## Why Symbol-Level Review?

Traditional approaches often review entire files:

```text
auth.py
   ↓
 Review Entire File
```

This creates unnecessary noise because only a small portion of the file may have changed.

This project instead reviews only affected symbols:

```text
auth.py
   ↓
 login()
   ↓
 Review Symbol
```

This approach better mirrors how experienced engineers perform code reviews.

Benefits:

* Higher signal-to-noise ratio.
* More focused feedback.
* Better scalability for larger files.
* Reduced review cost.

---

## LangGraph Workflow

The application is orchestrated using LangGraph.

### Workflow Diagram

```mermaid
graph TD
    Start([Start]) --> Analyze[analyze_changes]

    Analyze --> Router{Symbols Found?}

    Router -->|Yes| Review[review_symbols]
    Router -->|No| End1([END])

    Review --> Synthesize[synthesize]
    Synthesize --> End2([END])
```

---

## State Management

The workflow maintains state through a shared `ReviewState`.

```python
class ReviewState(TypedDict):
    changed_lines: dict
    changed_symbols: list
    symbol_reviews: list
    final_review: str
```

### State Fields

| Field           | Description                               |
| --------------- | ----------------------------------------- |
| changed_lines   | Modified line numbers grouped by file     |
| changed_symbols | Functions/classes enclosing changed lines |
| symbol_reviews  | Individual AI reviews for each symbol     |
| final_review    | Final synthesized review summary          |

---

## Workflow Nodes

### 1. analyze_changes

Responsibilities:

* Read Git changes.
* Parse diff hunks.
* Extract modified line numbers.
* Resolve modified lines to symbols using Tree-sitter.
* Discover symbol usages.
* Populate graph state.

Output:

```python
{
    "changed_lines": ...,
    "changed_symbols": ...
}
```

---

### 2. review_symbols

For each changed symbol:

* Build review context.
* Include symbol metadata.
* Include source code.
* Include usage locations.
* Generate an AI review.

Review dimensions:

* Design quality
* Maintainability
* Missing tests
* Refactoring opportunities
* Positive observations

Output:

```python
{
    "symbol_reviews": [...]
}
```

---

### 3. synthesize

Combines all symbol reviews into a single pull-request-style report.

Output sections:

* Summary
* Risks
* Missing Tests
* Refactoring Opportunities
* Positive Feedback

Output:

```python
{
    "final_review": "..."
}
```

---

## Conditional Routing

The workflow uses LangGraph conditional routing.

If no reviewable symbols are detected:

```text
analyze_changes
      ↓
     END
```

Otherwise:

```text
analyze_changes
      ↓
review_symbols
      ↓
synthesize
      ↓
     END
```

This avoids unnecessary LLM calls and reduces execution cost.

---

## Key Design Decisions

### 1. Symbol-Level Review Instead of File-Level Review

Rejected:

```text
File
 ↓
Review
```

Chosen:

```text
Changed Line
      ↓
 Tree-sitter
      ↓
 Function/Class
      ↓
   Review
```

Reason:

Developers reason about functions and classes, not arbitrary line numbers.

---

### 2. Repository-Aware Context

Rejected:

```text
Changed Symbol
      ↓
    Review
```

Chosen:

```text
Changed Symbol
      ↓
 Usage Discovery
      ↓
    Review
```

Reason:

Understanding where a symbol is used provides additional context and improves review quality.

---

### 3. Context Reduction

Rather than sending entire files to the LLM, the workflow narrows context to:

* Changed symbol
* Symbol source
* Symbol usages

This improves signal-to-noise ratio while reducing token consumption.

---

## Technology Stack

* Python
* LangGraph
* LangChain
* ChatGroq
* Tree-sitter
* Git
* ripgrep

---

## Future Improvements

Potential future enhancements:

* Automatic test discovery
* Tree-sitter call graph generation
* LSP integration
* Impact-based review prioritization
* Parallel symbol reviews
* IDE integration
* Pull request comment generation

---

## Conclusion

The goal of this project was to build an AI assistant that behaves more like an engineering partner than a simple diff reviewer.

By combining Git diffs, Tree-sitter-based symbol extraction, repository usage discovery, and LLM reasoning, the system performs targeted symbol-level reviews that provide more relevant and actionable feedback than traditional diff-only approaches.

The result is a lightweight but repository-aware AI Pair Engineer capable of assisting developers during the code review process.
