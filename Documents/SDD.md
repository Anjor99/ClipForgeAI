# ClipForge AI --- Software Design Document (SDD)

**Version:** 1.0\
**Status:** Proposed MVP design baseline\
**Last updated:** 9 December 2026\
**Deployment target:** Local-first Windows application with optional
external providers

> **Scope note:** This document consolidates the architecture decisions
> made during planning and references the eight diagram exports supplied
> in the project directory. The image files themselves were not attached
> in a form I could inspect here, so the diagram-specific details should
> be checked against the actual exports before treating this as a
> verified as-built specification. Unresolved items are explicitly
> marked as proposed decisions or open questions.

## 1. Introduction

### 1.1 Purpose

This Software Design Document describes ClipForge AI's proposed
architecture, components, workflows, data model, deployment model,
quality requirements, and implementation constraints. It is intended to
guide implementation and provide a technical reference for future
contributors and reviewers.

### 1.2 Product overview

ClipForge AI is a local-first autonomous multi-agent system for
producing faceless short-form videos for YouTube Shorts and Instagram
Reels. It discovers topic candidates, researches a selected topic,
develops a content strategy, writes a script, creates a storyboard,
obtains or generates visual assets, generates narration, assembles a
video, evaluates quality, and presents the result for human review.

Production may be autonomous, but publishing authorization remains with
the human user. In the MVP, ClipForge exports an approved video for
manual publishing. Direct platform publishing is a future integration.

### 1.3 Goals

-   Automate production from topic discovery through rendered short-form
    video.
-   Support faceless content and a hybrid visual approach: stock
    footage, generated visuals, and motion graphics.
-   Produce vertical videos for short-form platforms.
-   Run locally, with external services treated as optional integrations
    where practical.
-   Support resumable workflows, retries, versioned artifacts, and
    targeted revisions.
-   Require explicit human approval before a render is approved for
    export.
-   Keep providers replaceable through adapters.

### 1.4 MVP non-goals

-   Automated publishing to YouTube or Instagram.
-   Multi-tenant SaaS hosting.
-   Distributed microservices.
-   Training foundation models from scratch.
-   Guaranteed elimination of factual errors.
-   Support for every format and platform feature at launch.

## 2. Requirements

### 2.1 Functional requirements

  -----------------------------------------------------------------------
  ID                      Requirement             Priority
  ----------------------- ----------------------- -----------------------
  FR-01                   Create and manage a     Must
                          production job.         

  FR-02                   Discover multiple topic Must
                          candidates.             

  FR-03                   Research a selected     Must
                          topic and retain source 
                          references.             

  FR-04                   Validate research       Must
                          before strategy         
                          generation.             

  FR-05                   Generate strategy:      Must
                          audience, angle, hook,  
                          duration, and CTA.      

  FR-06                   Generate a script and   Must
                          scene-level storyboard. 

  FR-07                   Generate narration      Must
                          using a configurable    
                          TTS provider.           

  FR-08                   Obtain stock and/or     Must
                          generated visual        
                          assets.                 

  FR-09                   Assemble audio,         Must
                          visuals, captions, and  
                          motion graphics.        

  FR-10                   Run automated technical Must
                          and content-quality     
                          checks.                 

  FR-11                   Present a review        Must
                          package to the user.    

  FR-12                   Support approve,        Must
                          request revision, and   
                          reject decisions.       

  FR-13                   Route revisions to      Must
                          affected components and 
                          reuse valid artifacts.  

  FR-14                   Preserve artifact       Must
                          versions and review     
                          history.                

  FR-15                   Persist workflow        Must
                          checkpoints and resume  
                          interrupted jobs.       

  FR-16                   Export an approved      Must
                          video.                  

  FR-17                   Record task failures,   Must
                          retries, and actionable 
                          errors.                 

  FR-18                   Allow provider          Should
                          configuration without   
                          changing workflow       
                          logic.                  
  -----------------------------------------------------------------------

### 2.2 Non-functional requirements

-   **Local-first:** Core services run on the user's computer.
-   **Recoverability:** Restarting the application must not silently
    erase completed work or progress.
-   **Traceability:** Artifacts are traceable to a job, workflow
    execution, task, and input versions.
-   **Maintainability:** Separate orchestration, domain logic, adapters,
    persistence, and media processing.
-   **Resource awareness:** Avoid running multiple heavyweight local
    models concurrently on a 16 GB RAM laptop.
-   **Security:** Keep API keys out of source control and do not expose
    local services unnecessarily.
-   **Testability:** Test business logic, provider adapters, routing,
    and media operations independently.
-   **Extensibility:** Add LLM, research, stock media, TTS, and
    visual-generation providers behind interfaces.
-   **Usability:** Long-running work exposes status and progress rather
    than blocking the UI.

### 2.3 MVP acceptance criteria

A user can discover and select a topic, generate a research brief,
strategy, script and storyboard, generate audio and visuals, render a
vertical video, inspect a quality report, approve/request
revision/reject, apply a targeted revision, resume a recoverable job
after restart, and export an approved video while retaining prior
versions and review history.

## 3. System context

### 3.1 Primary actor: Human user / Creative Director

The user starts jobs, selects topics, configures preferences, reviews
scripts/captions/previews/reports, approves or requests changes, rejects
productions, and manually publishes exported content.

### 3.2 External systems

-   **LLM providers:** Local Ollama and optional cloud providers such as
    Groq.
-   **Research/search services:** Topic discovery and source retrieval.
-   **Stock media providers:** Retrieval of media with usage metadata.
-   **Visual generation providers:** Optional generated images or clips.
-   **TTS providers:** Local or cloud text-to-speech.

External responses are untrusted input. Validate outputs, handle
failures, and retain source/licensing metadata where available.

![System Context Diagram](./System_design/01-system-context.drawio.png)

## 4. Architecture overview

### 4.1 Architectural style

Use a **modular monolith with an asynchronous background worker and
workflow orchestration**. This avoids microservices overhead while
preserving clear internal boundaries. The frontend communicates with the
backend API. The API creates and manages jobs; a worker executes
long-running workflows.

### 4.2 Main components

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  React frontend                      Dashboard, configuration, progress,
                                      preview, review, export

  FastAPI backend                     HTTP API, validation, job
                                      management

  Workflow orchestrator               Workflow order, routing, retries,
                                      checkpoints, human interrupts

  Background worker                   Long-running agent and
                                      deterministic task execution

  Agent layer                         Bounded reasoning tasks with
                                      structured outputs

  Provider adapters                   LLM, search, stock media, image
                                      generation, TTS integrations

  Media pipeline                      Deterministic audio/video
                                      processing using FFmpeg

  Persistence layer                   Jobs, tasks, artifacts, reviews,
                                      checkpoints

  Local asset store                   Downloaded, generated,
                                      intermediate, and exported files
  -----------------------------------------------------------------------

### 4.3 Workflow, agents, and tools

-   **Workflow:** Defines what happens, when it happens, and which
    branch is taken.
-   **Agent:** Performs a bounded reasoning task and returns structured
    output.
-   **Tool:** Performs a deterministic operation such as downloading an
    asset, validating a schema, generating audio through a provider, or
    rendering with FFmpeg.

Agents do not coordinate the overall production lifecycle. The
orchestrator owns control flow. Not every operation should be an LLM
agent.

![High-Level Architecture Diagram](./System_design/02-High-level-architecture.png)

![Agent Architecture Diagram](./System_design/03-Agent_arcchitecture.png)

## 5. Agent and service design

### 5.1 Research Agent

Answers "What do we know about this topic?" It gathers source
references, extracts factual claims, identifies conflicts,
misconceptions and evidence gaps, and produces a structured research
brief. It must not invent citations.

### 5.2 Research validation gate

A validation service, not a second Quality Reviewer Agent. It checks
required fields, usable source references, evidence coverage for
important claims, and identified gaps. Failure can route back to
research or pause for user input after bounded retries.

### 5.3 Content Strategist Agent

Answers "What should we create from this research?" It defines audience,
angle, central message, hook, narrative structure, target duration, and
CTA.

### 5.4 Scriptwriter Agent

Creates concise narration structured into scenes/segments, with a hook,
coherent progression, and CTA. Script validation checks structure,
estimated duration, required sections, and alignment with strategy.

### 5.5 Visual Director Agent

Turns scenes into visual instructions, identifies required assets,
recommends stock/generated/motion-graphic treatment, and provides
timing/composition guidance.

### 5.6 Audio production service

Primarily deterministic pipeline work: generate narration through a TTS
adapter, optionally obtain music/sound effects, normalize/mix/trim
audio, validate output, and retain provider metadata.

### 5.7 Video rendering service

A deterministic pipeline that composes scene assets, timing, narration,
music, captions, transitions and motion graphics. FFmpeg is the primary
rendering engine. Record settings, output path, duration, dimensions,
and status.

### 5.8 Quality Reviewer and technical validators

There is one Quality Reviewer Agent after assembly. It evaluates
subjective qualities such as clarity, coherence, and alignment with the
intended content. Deterministic validators check file readability,
duration, dimensions/aspect ratio, audio stream integrity, required
captions, and configured blank/corrupt-frame checks.

A quality pass is not human approval. Failed checks should identify
affected components where possible and route to targeted correction.

### 5.9 Workflow orchestrator

Maintains job lifecycle, invokes agents/tools, runs audio and visual
branches concurrently where possible, joins branches before rendering,
applies validation gates, manages retries/timeouts/budgets, persists
checkpoints, pauses for review, and routes revisions to the earliest
affected stage. Validate LLM outputs before they influence workflow
routing.

## 6. End-to-end production workflow

1.  Create production job.
2.  Discover multiple topic candidates.
3.  Present candidates for user selection in the MVP.
4.  Research selected topic.
5.  Validate research brief.
6.  Develop content strategy.
7.  Generate and validate script.
8.  Create storyboard.
9.  Produce audio and gather/generate visuals; run these branches
    concurrently when their inputs are ready.
10. Assemble video.
11. Run technical checks and content-quality review.
12. Route failed quality checks to targeted correction and reassembly.
13. Create human review package after quality passes.
14. Human approves, requests revision, or rejects.
15. Analyze revision, resolve dependencies, and resume from earliest
    affected stage.
16. Re-run quality evaluation and human review for revised render.
17. Export approved render.
18. User publishes manually in the MVP.

Retries must be bounded. Use timeouts/backoff for transient provider
errors. Do not blindly retry deterministic validation failures. Preserve
completed artifacts.

![End-to-End Workflow Diagram](./System_design/04-end-to-end-workflow.png)

## 7. Job state machine and recovery

### 7.1 Proposed job states

  State                  Meaning
  ---------------------- -----------------------------------------------
  `CREATED`              Job exists but has not started
  `DISCOVERING`          Topic candidates are being discovered
  `RESEARCHING`          Selected topic is being researched
  `PLANNING`             Strategy, script, and storyboard are prepared
  `PRODUCING`            Audio and visual assets are produced
  `ASSEMBLING`           Video is rendered
  `QUALITY_CHECK`        Render is evaluated
  `NEEDS_CORRECTION`     Quality checks failed
  `AWAITING_APPROVAL`    Render is ready for human review
  `REVISION_REQUESTED`   User requested changes
  `APPROVED`             A specific render has explicit approval
  `EXPORTING`            Approved render is being exported
  `COMPLETED`            Export completed
  `PAUSED`               Job is intentionally paused
  `FAILED`               Job cannot continue automatically
  `REJECTED`             User rejected production
  `CANCELLED`            User cancelled job

### 7.2 Distinct status concepts

-   Job state describes the overall production lifecycle.
-   Task status describes an individual agent/tool execution.
-   Checkpoints store resumable workflow state.
-   Artifact versions identify outputs produced over time.

A job may be `PRODUCING` while its audio task is complete and visual
task is still running.

### 7.3 Recovery requirements

Persist workflow state at meaningful stage boundaries; persist
references to completed artifacts; resume from the last valid
checkpoint; make tasks idempotent where practical; avoid duplicate
external calls/renders on retry; record retry count, error type,
timestamps, and provider metadata without secrets.

`COMPLETED`, `REJECTED`, and `CANCELLED` are terminal states for the
current job lifecycle. Manual retry policy for `FAILED` must be
explicit.

![State Machine Diagram](./System_design/05-State-Diagram.png)

## 8. Human-in-the-loop review and revision management

### 8.1 Review package

Contains video preview, script/narration text, captions, quality
report/findings, and production metadata/artifact version identifiers.

### 8.2 Decisions

-   **Approve:** Approves the exact render under review.
-   **Request revision:** Stores instructions for targeted changes.
-   **Reject:** Stores rejection reason and ends/archives production
    according to product policy.

Inactivity or automated quality results must never imply approval.

### 8.3 Revision routing

A revision request captures target component, instruction, optional
scene/timestamp/asset reference, reason, target render/review version,
status, and timestamps.

A Revision Analyzer may interpret natural-language instructions and
propose affected components. A Dependency Resolver applies explicit
rules to identify invalidated outputs. The orchestrator executes the
revision plan.

### 8.4 Example dependency rules

  -----------------------------------------------------------------------
  Requested change        Likely affected outputs Usually reusable
  ----------------------- ----------------------- -----------------------
  Correct narration       Script, narration       Research and unaffected
  sentence                audio, captions, render visuals

  Change voice            Narration audio, mix,   Research, strategy,
                          render                  script, visuals

  Replace one scene       Selected scene asset,   Research, script,
  visual                  render                  narration, other
                                                  visuals

  Correct captions        Caption artifact,       Research, script,
                          render                  narration, visuals

  Change background music Audio mix, render       Research, script,
                                                  narration, visuals

  Change content angle    Strategy, script,       Research if still
                          storyboard, audio,      relevant
                          visuals, render         
  -----------------------------------------------------------------------

These are defaults, not unconditional rules. Resolve dependencies using
actual artifact inputs and versions to avoid reusing stale outputs.

### 8.5 Approval invalidation

Approval belongs to a specific render version. A new render is not
approved by an earlier approval. It must pass quality checks and be
reviewed again.

![Human-in-the-Loop Review Diagram](./System_design/06-Human-review-workflow.png)

## 9. Data and persistence design

### 9.1 Storage strategy

-   **SQLite:** Relational metadata and transactional records.
-   **Local filesystem:** Large media files, intermediate artifacts, and
    exports.
-   **Workflow checkpoint store:** Persistent orchestrator state. Select
    and test the LangGraph checkpointer backend with the SQLite setup.
-   **JSON columns:** Flexible payloads such as agent input/output,
    quality findings, and checkpoint snapshots. Keep core relationships
    and frequently queried fields relational.

### 9.2 Proposed entities

  -----------------------------------------------------------------------
  Entity                              Responsibility
  ----------------------------------- -----------------------------------
  `users`                             Local owner identity; optional for
                                      a strictly single-user prototype

  `production_jobs`                   Root production request

  `workflow_executions`               Workflow runs associated with a job

  `agent_tasks`                       Individual agent/tool execution
                                      records

  `workflow_checkpoints`              Persisted checkpoint
                                      references/snapshots

  `content_strategies`                Versioned creative direction

  `scripts`                           Versioned script content

  `scenes`                            Scene-level script/storyboard units

  `media_assets`                      Reusable media metadata and file
                                      locations

  `scene_assets`                      Mapping between scenes and assets

  `video_renders`                     Rendered output versions

  `audio_tracks`                      Audio artifact metadata and role

  `quality_reports`                   Quality results associated with a
                                      render

  `human_reviews`                     Human decision and feedback for a
                                      specific render

  `revision_requests`                 Structured instructions targeting a
                                      reviewed render
  -----------------------------------------------------------------------

### 9.3 Integrity rules

-   Every artifact must be associated with a job directly or through a
    parent artifact.
-   Version numbers must be unique within their intended scope.
-   A review references the exact render reviewed.
-   A revision references the review/render that prompted it.
-   Scene-to-asset mappings preserve usage type and order.
-   Define an explicit archival/deletion policy so files are not
    orphaned.
-   Validate file paths and restrict access to application-managed
    directories.
-   Retain source URL, provider, attribution/license notes, and
    retrieval time for external media when available.

### 9.4 Decisions to resolve before migrations

1.  Whether to retain `users` for future multi-user support.
2.  Add dedicated `research_briefs` and `research_sources` entities;
    research persistence is important to traceability.
3.  Decide whether audio tracks are reusable job-level artifacts. Prefer
    reusable artifacts plus explicit render-to-audio associations if
    reuse is needed.
4.  Decide whether captions need their own versioned artifact entity.
5.  Decide whether topic candidates need persistence.
6.  Define the ownership boundary between LangGraph checkpoints and
    application-level checkpoint records; avoid duplicate large
    snapshots.

![Database ER Diagram](./System_design/07-ER-diagram.png)

## 10. Proposed API design

These endpoints are a starting contract, not a claim that they are
implemented.

  -----------------------------------------------------------------------------------------------
  Method                  Endpoint                                        Purpose
  ----------------------- ----------------------------------------------- -----------------------
  `POST`                  `/api/jobs`                                     Create job

  `GET`                   `/api/jobs`                                     List jobs

  `GET`                   `/api/jobs/{job_id}`                            Get job and state

  `POST`                  `/api/jobs/{job_id}/start`                      Start production

  `POST`                  `/api/jobs/{job_id}/pause`                      Pause

  `POST`                  `/api/jobs/{job_id}/resume`                     Resume

  `POST`                  `/api/jobs/{job_id}/cancel`                     Cancel

  `GET`                   `/api/jobs/{job_id}/topics`                     List topic candidates

  `POST`                  `/api/jobs/{job_id}/topics/{topic_id}/select`   Select topic

  `GET`                   `/api/jobs/{job_id}/renders`                    List render versions

  `GET`                   `/api/renders/{render_id}/review`               Get review package

  `POST`                  `/api/renders/{render_id}/reviews`              Submit decision

  `POST`                  `/api/jobs/{job_id}/revisions`                  Create revision

  `GET`                   `/api/jobs/{job_id}/tasks`                      Inspect task history

  `GET`                   `/api/jobs/{job_id}/events`                     Retrieve progress

  `GET`                   `/api/renders/{render_id}/download`             Download approved
                                                                          render
  -----------------------------------------------------------------------------------------------

Long-running work is asynchronous. Start endpoints return identifiers
rather than waiting for production to finish. Polling is sufficient
initially; SSE/WebSockets can be added if live updates are needed.
Validate schemas, state transitions, and artifact identifiers.

## 11. Deployment architecture

### 11.1 Target environment

The MVP targets a Windows laptop with Intel Core i5-12500H, 16 GB RAM,
local disk, and Windows development environment. Available resources
vary with other running applications and model size.

### 11.2 Local runtime

  Component               Deployment
  ----------------------- --------------------------------------------
  React + Vite frontend   Local dev server or built static frontend
  FastAPI backend         Local process
  Background worker       Separate local process
  LangGraph               Application/worker process
  SQLite                  Local database file
  Media storage           Application-managed local directories
  Ollama                  Separate local model-serving process
  FFmpeg                  Local executable invoked by media pipeline

### 11.3 Optional external services

Cloud LLM, research/search APIs, stock media, cloud TTS, and
visual-generation providers. These require internet access and, where
applicable, credentials.

### 11.4 Deployment approach

Start with native local processes. Stabilize API/worker boundaries and
configuration. Introduce Docker Compose if it improves repeatability.
Keep access to host Ollama, FFmpeg, and files explicit; do not assume
containers can automatically access host services. Docker is a
convenience, not a product requirement.

![Deployment Architecture Diagram](./System_design/08-Deployment-architecture-diagram.png)

## 12. Provider integration design

### 12.1 Adapter interfaces

Define application-owned interfaces such as `LLMProvider`,
`ResearchProvider`, `StockMediaProvider`, `ImageGenerationProvider`, and
`TTSProvider`. Workflow code depends on these interfaces, not provider
SDK calls. Adapters normalize responses and translate provider-specific
failures into typed application errors.

### 12.2 Provider selection and fallback

Provider choice is configurable. Ollama supports local inference for
compatible tasks. Cloud fallback must be explicit; do not silently
transmit private content to an external provider. Record provider/model
used for each artifact. Handle rate limits, timeouts, authentication
errors, malformed outputs, and unavailable services.

### 12.3 Secrets

Use environment variables or a local secrets mechanism. Commit only
placeholder names in `.env.example`. Add `.env`, tokens, and local
secret files to `.gitignore`. Never log API keys or authorization
headers.

## 13. Error handling and observability

### 13.1 Error categories

Validation, provider/network, rate-limit/quota, model-output/schema,
asset-download/licensing metadata, filesystem, FFmpeg/render,
checkpoint-persistence, and user cancellation/state-transition errors.

### 13.2 Principles

Use bounded retries and backoff for transient failures. Do not retry
deterministic validation failures without changing inputs. Preserve
completed artifacts. Record task/job status. Provide concise user-facing
errors and detailed local diagnostics. Never mark a job complete if
required output validation failed.

### 13.3 Minimum telemetry

Record job/execution/task IDs, timestamps and durations, attempt count,
provider/model, artifact references, status, structured error category,
and usage metadata when available. Avoid logging sensitive user content
unless necessary and disclosed.

## 14. Security, privacy, and licensing

-   Bind local services to loopback by default.
-   Do not expose FastAPI, Ollama, or local storage publicly by default.
-   Validate paths and prevent path traversal.
-   Treat downloaded media and provider responses as untrusted.
-   Keep secrets out of Git.
-   Retain source and license/attribution metadata for third-party
    media.
-   Check provider terms and asset licenses before export/use.
-   Disclose when external providers receive prompts, scripts, or other
    content.
-   Do not automatically publish in the MVP.

## 15. Testing strategy

### Unit tests

Pydantic schemas, state transitions, dependency resolver, revision
normalization, provider adapters with mocks, file-path handling, and
script/scene validation.

### Integration tests

FastAPI with test database, persistence of jobs/tasks/reviews/revisions,
worker/orchestrator interaction, checkpoint resume, FFmpeg with small
test media, and provider adapter contracts.

### Workflow tests

Successful mocked end-to-end workflow; research validation failure;
provider timeout/retry exhaustion; parallel branch completion; quality
failure and targeted correction; approval/export; revision/re-review;
rejection/cancellation; worker restart/recovery.

### End-to-end tests

Use browser automation to test job creation, topic selection, progress,
review package, decisions, and export availability only for approved
renders.

### Suggested tools

`pytest`, `httpx`, React Testing Library, Playwright, Ruff, and Mypy.

## 16. Proposed technology stack

  -----------------------------------------------------------------------
  Area                    Proposed technology     Notes
  ----------------------- ----------------------- -----------------------
  Frontend                React, Vite, TypeScript Local UI

  Styling                 Tailwind CSS            UI styling

  Backend                 Python 3.12+, FastAPI   HTTP API

  Validation              Pydantic                Request/structured
                                                  output validation

  ORM                     SQLAlchemy              Relational persistence

  Database                SQLite                  Local MVP

  Orchestration           LangGraph               Stateful workflow and
                                                  human interrupts

  Local LLM               Ollama                  Local model serving

  Optional cloud LLM      Groq or another adapter External inference

  Video processing        FFmpeg                  Deterministic media
                                                  pipeline

  Testing                 pytest, HTTPX, React    Layered testing
                          Testing Library,        
                          Playwright              

  Quality                 Ruff, Mypy              Linting, formatting,
                                                  typing
  -----------------------------------------------------------------------

Pin actual dependency versions in project files during implementation;
this document does not prescribe unverified versions.

## 17. Repository structure

``` text
ClipForgeAI/
├── README.md
├── docs/
│   └── system-design/
│       ├── SDD.md
│       ├── diagrams/
│       │   ├── 01-system-context.drawio
│       │   ├── 02-high-level-architecture.drawio
│       │   ├── 03-agent-architecture.drawio
│       │   ├── 04-end-to-end-workflow.drawio
│       │   ├── 05-state-diagram.drawio
│       │   ├── 06-human-review-workflow.drawio
│       │   ├── 07-er-diagram.drawio
│       │   └── 08-deployment-architecture.drawio
│       └── exported/
│           ├── 01-system-context.png
│           ├── 02-high-level-architecture.png
│           ├── 03-agent-architecture.png
│           ├── 04-end-to-end-workflow.png
│           ├── 05-state-diagram.png
│           ├── 06-human-review-workflow.png
│           ├── 07-er-diagram.png
│           └── 08-deployment-architecture.png
├── backend/
├── frontend/
├── tests/
├── .env.example
└── .gitignore
```

The names above are normalized recommendations. Existing image exports
can be retained or renamed consistently when committed.

## 18. Implementation roadmap

### Phase 0 --- Design baseline

Review/finalize diagrams, resolve data-model decisions, define Pydantic
schemas and provider interfaces, and finalize state transitions and
revision dependency rules.

**Exit:** Core responsibilities and contracts are clear enough to
implement without guessing.

### Phase 1 --- Project foundation

Set up frontend/backend, linting, formatting, typing and tests;
configure SQLite/SQLAlchemy; implement job APIs, configuration, and
logging.

**Exit:** User can create a job and view persisted status.

### Phase 2 --- Workflow foundation

Add LangGraph workflow, worker boundary, task records, checkpoints,
pause/resume/cancel, and retry policies.

**Exit:** Test workflow persists progress and resumes after restart.

### Phase 3 --- Research and writing

Implement topic discovery, Research Agent and validation, Strategist,
Scriptwriter, structured output validation, and source persistence.

**Exit:** A selected topic produces a validated brief, strategy, and
script.

### Phase 4 --- Media production

Implement storyboard/scene models, TTS, stock/generated visual
integrations, asset storage, and FFmpeg assembly.

**Exit:** Script and storyboard produce a playable vertical video.

### Phase 5 --- Quality and human review

Implement deterministic checks, Quality Reviewer, review package, and
decision APIs/UI.

**Exit:** User can review and explicitly approve, revise, or reject a
render.

### Phase 6 --- Targeted revision and export

Implement revision analysis, dependency resolution, artifact reuse,
re-render/re-review, and approved export.

**Exit:** Targeted revisions preserve valid artifacts and require fresh
approval.

### Phase 7 --- Hardening

Test recovery/provider outages, add resource/concurrency limits, improve
diagnostics, document installation/troubleshooting, and validate
licensing workflow.

**Exit:** MVP is repeatable, recoverable, and demonstrable on the target
laptop.

## 19. Open decisions and risks

  -----------------------------------------------------------------------
  Item                    Open question / risk    Proposed direction
  ----------------------- ----------------------- -----------------------
  Topic selection         Always require user     Yes for MVP; autonomous
                          selection?              selection later

  Research persistence    Final normalized        Add dedicated research
                          brief/source schema?    entities

  Audio artifacts         Reusable across         Reusable artifacts with
                          renders?                render associations

  Captions                Independent versioned   Yes if targeted caption
                          artifacts?              edits are supported

  Topic candidates        Persist for later       Likely yes
                          selection?              

  Checkpoints             How map LangGraph and   Choose one
                          app-level records?      authoritative store

  Worker                  Which queue/process     Separate local worker;
                          mechanism initially?    keep it simple

  Provider fallback       Which failures allow    Explicit configuration
                          cloud fallback?         and visible policy

  Video specification     Resolution, FPS, codec, Define presets before
                          bitrate, duration?      renderer implementation

  Asset licensing         How surface             Persist and display
                          attribution/usage       source/license metadata
                          restrictions?           

  Resource limits         Safe model/media        Start conservatively
                          concurrency?            and measure
  -----------------------------------------------------------------------

Key risks include local model/render resource contention, external API
outages/costs, factual errors in generated content, media licensing
restrictions, stale artifact reuse after revisions, and inconsistent
database/filesystem/checkpoint state.

## 20. Glossary

  -----------------------------------------------------------------------
  Term                                Meaning
  ----------------------------------- -----------------------------------
  Production job                      User request to create one
                                      short-form video

  Workflow execution                  One run/attempt of the production
                                      workflow

  Agent task                          Bounded reasoning task performed by
                                      an agent

  Tool                                Deterministic operation invoked by
                                      workflow

  Artifact                            Generated/collected output such as
                                      brief, script, audio, visual,
                                      captions, or render

  Checkpoint                          Persisted workflow state used to
                                      resume

  Render                              Composed video output

  Review package                      Render and supporting information
                                      presented to reviewer

  Revision request                    User instruction to change part of
                                      a production

  Dependency resolver                 Logic identifying downstream
                                      artifacts invalidated by a change

  Provider adapter                    Application-owned interface around
                                      a local/external provider
  -----------------------------------------------------------------------

## 21. Document maintenance

This is a living design document. Update it when technology choices,
component responsibilities, state transitions, revision rules, schema,
providers, or deployment assumptions change. Keep diagrams synchronized.
During implementation, distinguish proposed design from implemented
behavior.
