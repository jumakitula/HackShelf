"""Ten real, verified winning hackathon projects grounded in official public announcements
and the CC0-licensed dripston/hackathon-winners directory.

All descriptions, technologies, awards, and URLs are strictly factual.
Where a project's GitHub repository is not publicly listed, github_url is None.
"""

from __future__ import annotations

from models import RawProjectData, SourceInfo

DIRECTORY_SOURCE_URL = "https://github.com/dripston/hackathon-winners"


def load_curated_real_winners() -> list[RawProjectData]:
    return [
        RawProjectData(
            raw_id="imagine-cup-2025:argus",
            title="Argus",
            hackathon_name="Microsoft Imagine Cup",
            year=2025,
            award="World Champion",
            award_tier="grand_prize",
            original_url="https://techcommunity.microsoft.com/blog/studentdeveloperblog/announcing-the-2025-imagine-cup-world-champion/4414342",
            github_url=None,
            demo_url=None,
            technologies_hint=[
                "Wi-R",
                "Azure AI Foundry",
                "Azure OpenAI Service",
                "Azure AI Speech",
                "Edge Computing",
                "Haptic Feedback",
            ],
            source=SourceInfo(
                source_name="microsoft_techcommunity_via_dripston",
                source_url=DIRECTORY_SOURCE_URL,
                license_note="Facts drawn from official Microsoft Imagine Cup 2025 World Champion announcement; indexed via CC0 dripston/hackathon-winners.",
            ),
            raw_text="""Subtitle: Two-part low-vision wearable using Wi-R skin-surface conduction and hybrid edge-cloud AI
Overview: Argus is a two-part AI-powered wearable device that helps people with low vision navigate and interpret their physical surroundings in real time.
Problem: Existing smart glasses and vision-assistance wearables often struggle with battery endurance, bulky optics, and latency when transmitting continuous video streams over power-hungry Wi-Fi or Bluetooth links.
Solution: Argus separates a lightweight eyeglass-mounted camera from a dedicated portable compute unit, connecting them with ultra-low-power Wi-R wireless communication while combining local edge processing with cloud AI inference on Microsoft Azure.
Architecture Summary: The system uses a split-compute hardware architecture paired with a hybrid edge-cloud software pipeline to balance power efficiency and reasoning capability.
Implementation Details:
- An eyeglass-mounted lightweight camera captures live video feeds of the user's immediate environment.
- A dedicated portable compute module handles local edge operations for immediate, low-latency commands.
- Wi-R wireless technology uses skin surface conduction between wearable components, documented by Microsoft as consuming up to 100 times less power than traditional Wi-Fi.
- Complex visual tasks such as image analysis, object identification, and facial recognition are offloaded to Azure AI Foundry and Azure OpenAI Service.
- Azure AI Speech drives natural voice interaction, while integrated haptic actuators deliver touch-based spatial navigation cues.
Key Features:
- Discreet eyeglass-mounted camera paired with portable compute unit
- Ultra-low-power Wi-R inter-device communication
- Dual sensory feedback combining voice responses and haptic guidance
- Hybrid edge-cloud inference for low-latency navigation and complex scene understanding
Technologies:
- Wi-R
- Azure AI Foundry
- Azure OpenAI Service
- Azure AI Speech
- Edge Computing
- Haptic Feedback
Innovation: Decoupling the camera from the compute module via skin-surface-conduction Wi-R communication directly addresses the thermal, weight, and battery constraints that limit conventional smart-glass designs.
Technical Takeaways:
- Split wearable architectures can preserve everyday eyeglass ergonomics while accommodating stronger local compute in a pocketable unit.
- Routing lightweight commands locally and heavy multimodal inference to the cloud creates practical latency/capability trade-offs for assistive hardware.
- Combining haptic spatial cues with voice avoids overloading the user's auditory channel during street navigation.""",
        ),
        RawProjectData(
            raw_id="gemini-api-2024:jayu",
            title="Jayu",
            hackathon_name="Gemini API Developer Competition",
            year=2024,
            award="Best Overall App",
            award_tier="grand_prize",
            original_url="https://developers.googleblog.com/announcing-the-winners-of-the-gemini-api-developer-competition/",
            github_url=None,
            demo_url=None,
            technologies_hint=[
                "Gemini API",
                "Gemini 1.5 Pro",
                "Computer Vision",
                "Multimodal AI",
            ],
            source=SourceInfo(
                source_name="google_developers_blog_via_dripston",
                source_url=DIRECTORY_SOURCE_URL,
                license_note="Facts drawn from Google Developers Blog announcement of Gemini API Developer Competition winners; indexed via CC0 dripston/hackathon-winners.",
            ),
            raw_text="""Subtitle: Background desktop AI assistant with multimodal screen awareness and OS-level interaction
Overview: Jayu is a background-running personal AI assistant that operates natively across desktop applications including web browsers, code editors, music players, and games.
Problem: Most LLM assistants live inside isolated browser tabs or chat windows, forcing developers and users to manually copy context between applications and execute repetitive desktop actions themselves.
Solution: Jayu stays resident in the desktop environment, combining Gemini's multimodal screen understanding with voice commands, hand-gesture vision, and simulated OS-level input execution.
Architecture Summary: Jayu connects continuous multimodal context extraction from the active screen to structured action execution at the operating-system level.
Implementation Details:
- Uses Gemini API (Gemini 1.5 Pro) multimodal capabilities to interpret visual cues and active window context across browsers, code editors, and media players.
- Translates voice and visual intent into simulated system-level inputs to trigger shortcuts, automate workflows, and run live translations.
- Integrates computer vision gesture tracking so users can execute scrolling and navigation actions with hand movements.
- Employs strict prompt engineering and structured output constraints to keep Gemini following deterministic system-level logic without drifting.
Key Features:
- Cross-application context awareness outside a browser tab
- Voice-driven desktop workflow automation and live translation
- Hand-gesture controls via computer vision
- Structured action mapping from multimodal screen analysis
Technologies:
- Gemini API
- Gemini 1.5 Pro
- Computer Vision
- Multimodal AI
Innovation: Treating the entire desktop screen as live multimodal context turns an LLM from a passive Q&A sidebar into an ambient operating-system collaborator.
Technical Takeaways:
- When LLMs drive OS-level actions, output structuring and tight prompt contracts matter as much as raw model intelligence.
- Ambient desktop tools reduce context-switching friction compared to tab-bound chat interfaces.""",
        ),
        RawProjectData(
            raw_id="gemini-api-2024:gaze-link",
            title="Gaze Link",
            hackathon_name="Gemini API Developer Competition",
            year=2024,
            award="Best Android App",
            award_tier="category_winner",
            original_url="https://developers.googleblog.com/announcing-the-winners-of-the-gemini-api-developer-competition/",
            github_url="https://github.com/Jonassunhk/Gaze-Link",
            demo_url=None,
            technologies_hint=[
                "Android",
                "Gemini 1.5 Flash",
                "Eye Tracking",
                "Camera Calibration",
                "Audio Feedback",
            ],
            source=SourceInfo(
                source_name="google_developers_blog_and_github",
                source_url=DIRECTORY_SOURCE_URL,
                license_note="Facts verified against Google Developers Blog and public GitHub repo Jonassunhk/Gaze-Link.",
            ),
            raw_text="""Subtitle: Low-cost Android eye-gesture communication app powered by Gemini 1.5 Flash
Overview: Gaze Link is an open-source, low-cost Android eye-tracking communication application built for people with ALS and severe motor or verbal disabilities.
Problem: Dedicated hardware eye-tracking AAC (augmentative and alternative communication) devices are expensive, and spelling full sentences letter-by-letter via gaze is slow and fatiguing.
Solution: Gaze Link runs on commodity Android hardware and pairs camera-based eye-gesture input with Gemini 1.5 Flash to expand single words or sparse keywords into complete, grammatically correct sentences.
Architecture Summary: The mobile app combines real-time camera calibration and eye-gesture input with low-latency cloud language expansion to maximize communication throughput.
Implementation Details:
- Uses Gemini 1.5 Flash for fast, context-aware word prediction and full-sentence generation from minimal keyword input.
- Implements dedicated Android modules for camera-based calibration, assistive settings configuration, audio feedback, and usage analytics.
- Designed around sparse keyword inputs to minimize eye strain compared to full character-by-character keyboard scanning.
Key Features:
- Commodity Android camera-based eye-gesture interface
- Keyword-to-full-sentence expansion using Gemini 1.5 Flash
- Audio speech feedback and per-user calibration flow
- Open-source repository structure available for community inspection
Technologies:
- Android
- Gemini 1.5 Flash
- Eye Tracking
- Camera Calibration
- Audio Feedback
Innovation: Offloading sentence formulation to a fast, low-latency LLM removes the need for exhaustive letter selection while replacing specialized hardware with an accessible smartphone camera.
Technical Takeaways:
- Pairing low-bandwidth assistive input signals with fast inference models like Gemini 1.5 Flash can dramatically raise effective user words-per-minute.
- Modularizing calibration, feedback, and inference keeps assistive mobile apps maintainable and testable.""",
        ),
        RawProjectData(
            raw_id="aws-ai-agent-2025:ecolafaek",
            title="EcoLafaek",
            hackathon_name="AWS AI Agent Global Hackathon",
            year=2025,
            award="Winner",
            award_tier="grand_prize",
            original_url="https://dev.to/kazuya_dev/aws-reinvent-2025-keynote-with-dr-swami-sivasubramanian-217d",
            github_url="https://github.com/tysjosh/EcoLafaek",
            demo_url="https://ecolafaek.com",
            technologies_hint=[
                "Amazon Bedrock AgentCore",
                "Amazon Bedrock Nova-Pro",
                "Amazon Titan Embeddings",
                "Playwright",
                "FastAPI",
                "Python",
                "Flutter",
                "Dart",
                "Next.js",
                "TiDB Cloud",
                "Leaflet.js",
                "AWS Lightsail",
                "Vercel",
            ],
            source=SourceInfo(
                source_name="github_and_devpost_via_dripston",
                source_url=DIRECTORY_SOURCE_URL,
                license_note="Facts verified against public GitHub repository tysjosh/EcoLafaek and AWS AI Agent Global Hackathon coverage.",
            ),
            raw_text="""Subtitle: Autonomous multi-component waste-monitoring AI agent for Timor-Leste
Overview: EcoLafaek is an autonomous AI-powered environmental monitoring and waste-management platform built for Timor-Leste, combining citizen reporting with multi-round agentic analysis.
Problem: Municipalities and communities lack real-time, geo-tagged visibility into illegal dumping and waste severity, making coordinated cleanup and policy reporting difficult.
Solution: EcoLafaek lets citizens submit geo-tagged waste photos from a mobile app while an Amazon Bedrock AgentCore system classifies waste images, indexes semantic reports in TiDB Cloud, runs data-visualization code, and serves public analytics maps.
Architecture Summary: A multi-tier stack separates citizen capture (Flutter), backend orchestration (FastAPI on AWS Lightsail), autonomous agent execution (Bedrock AgentCore), vector-enabled SQL storage (TiDB Cloud), and community/admin dashboards (Next.js).
Implementation Details:
- Amazon Bedrock AgentCore powers the autonomous runtime (`agentcore_app.run()`) and multi-round tool orchestration.
- Amazon Bedrock Nova-Pro performs multimodal reasoning, tool sequencing, and image classification for waste type and severity.
- Amazon Titan Embeddings generates 1024-dimensional vector embeddings stored inside TiDB Cloud alongside relational waste reports for semantic search.
- AgentCore Code Interpreter executes Python code dynamically to produce charts and analytical visualizations; the Browser Tool performs Playwright-based web scraping.
- FastAPI serves asynchronous API endpoints hosted on AWS Lightsail, while Flutter/Dart handles cross-platform citizen mobile reporting.
- Next.js (deployed on Vercel) powers both the public geospatial dashboard (with Leaflet.js / Folium maps, leaderboards, and agent chat) and a localized admin panel.
Key Features:
- Geo-tagged waste photo submission via Flutter Android/iOS app
- Multimodal waste classification and severity scoring
- Semantic similarity search over 1024-d Titan embeddings in TiDB Cloud
- Interactive geospatial community dashboard with autonomous agent chat and dynamic charts
Technologies:
- Amazon Bedrock AgentCore
- Amazon Bedrock Nova-Pro
- Amazon Titan Embeddings
- Playwright
- FastAPI
- Python
- Flutter
- Dart
- Next.js
- TiDB Cloud
- Leaflet.js
- AWS Lightsail
- Vercel
Innovation: Consolidating relational report storage and 1024-dimensional vector embeddings in TiDB Cloud eliminates a separate vector store while enabling agentic semantic analysis directly alongside geospatial maps.
Technical Takeaways:
- Separating capture, orchestration, agent tools, and dashboards lets each surface evolve cleanly within a single hackathon codebase.
- Multimodal LLMs paired with code-interpreter tools turn unstructured citizen photos into structured civic analytics.""",
        ),
        RawProjectData(
            raw_id="gemma-3n-2025:gemma-vision",
            title="Gemma Vision",
            hackathon_name="Gemma 3n Impact Challenge",
            year=2025,
            award="1st Place",
            award_tier="grand_prize",
            original_url="https://blog.google/innovation-and-ai/technology/developers-tools/developers-changing-lives-with-gemma-3n/",
            github_url="https://github.com/TGTech06/gemma-vision",
            demo_url=None,
            technologies_hint=[
                "Gemma 3n",
                "Flutter",
                "VoiceOver",
                "TalkBack",
                "On-Device AI",
                "8BitDo Micro",
            ],
            source=SourceInfo(
                source_name="google_blog_and_github_via_dripston",
                source_url=DIRECTORY_SOURCE_URL,
                license_note="Facts verified against Google Gemma 3n Impact Challenge winners blog and public repo TGTech06/gemma-vision.",
            ),
            raw_text="""Subtitle: Fully offline, on-device multimodal visual assistant for visually impaired users
Overview: Gemma Vision is an on-device AI visual assistant designed for visually impaired individuals, running completely offline after the initial model download.
Problem: Cloud-dependent vision assistants stop working in areas with poor connectivity, introduce round-trip latency, and transmit sensitive continuous camera imagery to remote servers.
Solution: Gemma Vision runs Google's Gemma 3n multimodal model directly on a chest-mounted smartphone, paired with tactile physical button controls and native OS screen readers for private, hands-free assistance.
Architecture Summary: A Flutter cross-platform mobile client wraps local Gemma 3n vision, text, and audio pipelines with hardware controller bindings and screen-reader accessibility hooks.
Implementation Details:
- Runs Google Gemma 3n locally on-device for offline multimodal processing across vision, text, and audio pipelines.
- Built with Flutter for cross-platform mobile edge deployment.
- Processes live camera feeds from a chest-mounted smartphone so users holding white canes keep both hands free.
- Integrates an 8BitDo Micro Bluetooth controller (plus voice commands) for tactile, eyes-free triggering instead of touchscreen menus.
- Supports native screen readers including iOS VoiceOver and Android TalkBack, operating offline after model download to protect user privacy.
Key Features:
- Completely offline inference post-model download
- Hands-free chest-mounted smartphone capture workflow
- Physical tactile input via 8BitDo Micro controller
- Full VoiceOver and TalkBack accessibility integration
Technologies:
- Gemma 3n
- Flutter
- VoiceOver
- TalkBack
- On-Device AI
- 8BitDo Micro
Innovation: Combining an open on-device multimodal model with an inexpensive tactile gamepad solves both connectivity privacy and the touchscreen usability barrier simultaneously.
Technical Takeaways:
- Designing for assistive use means treating physical ergonomics (hands-free mount, tactile triggers) as core engineering requirements, not afterthoughts.
- On-device multimodal models like Gemma 3n make privacy-first offline utilities viable on standard consumer phones.""",
        ),
        RawProjectData(
            raw_id="treehacks-2026:reporx",
            title="RepoRx",
            hackathon_name="TreeHacks",
            year=2026,
            award="1st Place, RunPod Challenge",
            award_tier="sponsor_award",
            original_url="https://devpost.com/software/reporx",
            github_url=None,
            demo_url="https://devpost.com/software/reporx",
            technologies_hint=[
                "RunPod Serverless",
                "NVIDIA Blackwell",
                "DiffDock",
                "RCSB Protein Data Bank",
                "PubChem",
                "RDKit",
                "Perplexity AI",
                "3D Visualization",
            ],
            source=SourceInfo(
                source_name="devpost_and_runpod_via_dripston",
                source_url=DIRECTORY_SOURCE_URL,
                license_note="Facts verified against Devpost submission reporx and RunPod TreeHacks 2026 winners recap.",
            ),
            raw_text="""Subtitle: AI-native pre-wet-lab cancer drug repurposing pipeline on serverless GPUs
Overview: RepoRx is an AI-native computational research engine that accelerates pre-wet-lab cancer drug repurposing by matching existing FDA-approved compounds against disease-linked proteins.
Problem: Identifying promising drug-repurposing candidates traditionally requires months of fragmented literature review, chemical library filtering, and computationally heavy molecular docking before wet-lab validation can begin.
Solution: Given a single cancer-type input, RepoRx automates literature synthesis, target protein retrieval, compound library expansion, parallel GPU molecular docking with DiffDock, confidence ranking, and interactive 3D reporting.
Architecture Summary: An automated bioinformatics pipeline orchestrates public structural/chemical APIs, RDKit preprocessing, RunPod Serverless GPU docking batches, and report synthesis into a single interactive viewer.
Implementation Details:
- Fetches high-resolution target protein structures from the RCSB Protein Data Bank.
- Queries PubChem to expand candidate compound libraries of existing drugs.
- Uses RDKit to canonicalize SMILES molecular strings for reliable docking input compatibility.
- Executes parallelized DiffDock molecular docking simulations on RunPod Serverless GPUs (including NVIDIA Blackwell architecture nodes) to predict multi-pose protein-ligand interactions and confidence scores on a 0-1 scale.
- Uses Perplexity AI to synthesize structured research summaries and final reports based on docking outputs.
- Provides an interactive 3D visualizer (e.g., viewing molecules like Sorafenib docked to target proteins) paired with an assistant interface.
Key Features:
- End-to-end automated pipeline triggered from a single cancer-type query
- Parallelized serverless GPU docking with DiffDock confidence scoring
- SMILES canonicalization via RDKit before batch simulation
- Interactive 3D protein-ligand pose viewer and synthesized report output
Technologies:
- RunPod Serverless
- NVIDIA Blackwell
- DiffDock
- RCSB Protein Data Bank
- PubChem
- RDKit
- Perplexity AI
- 3D Visualization
Innovation: Orchestrating established open scientific databases (RCSB PDB, PubChem, RDKit) with elastic serverless GPU bursts collapses a multi-tool research workflow into one interactive web flow.
Technical Takeaways:
- Canonicalizing chemical inputs (SMILES via RDKit) upstream prevents costly silent failures inside GPU docking batches.
- Serverless GPU burst execution fits sporadic scientific compute workloads far better than always-on GPU clusters.""",
        ),
        RawProjectData(
            raw_id="google-ai-2024:gemini-movie-detectives",
            title="Gemini Movie Detectives",
            hackathon_name="Google AI Hackathon",
            year=2024,
            award="2nd Place Overall",
            award_tier="grand_prize",
            original_url="https://googleai.devpost.com/project-gallery",
            github_url="https://github.com/vojay-dev/gemini-movie-detectives-api",
            demo_url=None,
            technologies_hint=[
                "Python",
                "FastAPI",
                "Pydantic",
                "Poetry",
                "Google Gemini Pro",
                "Vertex AI",
                "RAG",
                "Firestore",
                "Firebase",
                "TMDB API",
                "Wikipedia API",
                "httpx",
                "Vue.js",
                "Vite",
                "Tailwind CSS",
                "daisyUI",
                "Vue Flow",
                "Docker",
            ],
            source=SourceInfo(
                source_name="devpost_and_github_via_dripston",
                source_url=DIRECTORY_SOURCE_URL,
                license_note="Facts verified against Google AI Hackathon Devpost gallery and public repositories vojay-dev/gemini-movie-detectives-api & -ui.",
            ),
            raw_text="""Subtitle: RAG-grounded adaptive movie trivia game built with FastAPI, Gemini Pro, and Vue Flow
Overview: Gemini Movie Detectives is an AI-driven interactive educational movie trivia game designed as a proof-of-concept for adaptive learning using grounded external knowledge.
Problem: Standalone LLM trivia games frequently hallucinate facts, repeat static questions, and lack structured feedback connecting clues back to verifiable reference sources.
Solution: The project pairs Retrieval-Augmented Generation (RAG) over live TMDB and Wikipedia data with a FastAPI + Pydantic backend and an interactive Vue.js 3.4 frontend featuring node-based graph flows via Vue Flow.
Architecture Summary: Cleanly split into dedicated API and UI repositories, grounding Gemini Pro generation in live external movie metadata and encyclopedia entries.
Implementation Details:
- Backend API built with Python 3.12, FastAPI, Pydantic, and Poetry dependency management.
- Fetches grounded movie metadata and factual context asynchronously from the TMDB API and Wikipedia API using httpx.
- Runs RAG-assisted question generation through Google Gemini Pro via Vertex AI / Google AI.
- Uses Firestore and Firebase for user management and game state, packaged with Docker for deployment.
- Frontend built with Vue.js 3.4, Vite, Tailwind CSS, daisyUI, and Vue Flow to render interactive graph layouts and progression paths.
Key Features:
- Grounded trivia generation combining TMDB API and Wikipedia API context
- Interactive graph-based gameplay visualization using Vue Flow
- Clean split between typed FastAPI backend and Vue 3 SPA frontend
- Adaptive educational trivia flow proving RAG-backed interactive learning
Technologies:
- Python
- FastAPI
- Pydantic
- Poetry
- Google Gemini Pro
- Vertex AI
- RAG
- Firestore
- Firebase
- TMDB API
- Wikipedia API
- httpx
- Vue.js
- Vite
- Tailwind CSS
- daisyUI
- Vue Flow
- Docker
Innovation: Grounding LLM question generation in live structured APIs (TMDB + Wikipedia) prevents hallucinated clues while keeping trivia replayable without pre-authored static databases.
Technical Takeaways:
- Async HTTP fetching with httpx plus strict Pydantic schemas makes external API grounding clean and reliable in FastAPI.
- Visual flow libraries like Vue Flow elevate LLM interactions beyond linear chat bubbles.""",
        ),
        RawProjectData(
            raw_id="google-ai-2024:nested",
            title="Nested",
            hackathon_name="Google AI Hackathon",
            year=2024,
            award="1st Place Overall",
            award_tier="grand_prize",
            original_url="https://googleai.devpost.com/project-gallery",
            github_url=None,
            demo_url=None,
            technologies_hint=[
                "React",
                "TypeScript",
                "Material UI",
                "Python",
                "Flask",
                "Firebase",
                "Google Gemini API",
                "Google Maps API",
                "Google Places API",
                "Google Distance Matrix",
                "Google Geocoding",
                "Google OAuth",
                "Google People API",
            ],
            source=SourceInfo(
                source_name="devpost_via_dripston",
                source_url=DIRECTORY_SOURCE_URL,
                license_note="Facts verified against Google AI Hackathon Devpost gallery and official Nested submission.",
            ),
            raw_text="""Subtitle: AI-assisted city relocation planner combining Gemini reasoning with Google Maps APIs
Overview: Nested is a desktop-first web application that helps people relocating to a new city find neighborhoods and local places—such as grocery stores, gyms, and museums—matched to their existing lifestyle preferences.
Problem: Moving to an unfamiliar city requires manually cross-referencing dozens of map searches, commute distances, and personal routines without an easy way to transfer habits from a previous home.
Solution: Nested analyzes user lifestyle preferences and Google Maps history, then combines the Google Gemini API with Google Maps Platform APIs to rank and explain tailored local recommendations.
Architecture Summary: A React + TypeScript frontend communicates with a Python Flask backend that orchestrates Gemini reasoning over geospatial data from multiple Google Maps APIs.
Implementation Details:
- Built the frontend in React, TypeScript, and Material UI.
- Implemented the backend service in Python using Flask with Firebase and Google Identity Toolkit for identity handling.
- Connected Google Gemini API (via Google AI Studio) to synthesize preference profiles and match destination locations.
- Combined Google Maps API, Google Places API, Google Distance Matrix, Google Geocoding, Google OAuth, and Google People API to compute real proximity and place metadata.
Key Features:
- Personalized relocation recommendations derived from lifestyle habits
- Multi-API geospatial grounding using Places, Geocoding, and Distance Matrix
- Tailored discovery across everyday categories such as groceries, gyms, and museums
- Clean desktop-first Material UI planning interface
Technologies:
- React
- TypeScript
- Material UI
- Python
- Flask
- Firebase
- Google Gemini API
- Google Maps API
- Google Places API
- Google Distance Matrix
- Google Geocoding
- Google OAuth
- Google People API
Innovation: Pairing personal preference signals with real Distance Matrix and Places queries grounds LLM recommendations in actual geography rather than generic city summaries.
Technical Takeaways:
- Chaining an LLM with deterministic geospatial APIs (Places + Distance Matrix) keeps recommendations verifiable and directly actionable.
- Narrow, high-intent user flows (relocation discovery) highlight multimodal and API-integration strengths better than open-ended travel chat.""",
        ),
        RawProjectData(
            raw_id="elevenlabs-worldwide:hugo-tour-guide",
            title="Hugo Tour Guide",
            hackathon_name="ElevenLabs Worldwide Hackathon",
            year=2025,
            award="1st Place (Online Winner)",
            award_tier="grand_prize",
            original_url="https://elevenlabs.io/blog/announcing-the-winners-of-the-elevenlabs-worldwide-hackathon",
            github_url="https://github.com/drbearcub/hugo",
            demo_url=None,
            technologies_hint=[
                "ElevenLabs API",
                "OpenAI Whisper",
                "Google Maps API",
                "Google Places API",
                "Google Custom Search",
                "React",
                "Python",
            ],
            source=SourceInfo(
                source_name="elevenlabs_blog_and_github_via_dripston",
                source_url=DIRECTORY_SOURCE_URL,
                license_note="Facts verified against ElevenLabs official winners blog and public repo drbearcub/hugo.",
            ),
            raw_text="""Subtitle: Voice-activated AI travel companion combining Whisper, ElevenLabs, and live maps
Overview: Hugo Tour Guide is a voice-activated AI travel companion that plans routes, maps journeys, and answers historical and cultural questions on the go.
Problem: Travelers exploring cities on foot rarely want to read long mobile articles or tap through map filters while navigating unfamiliar streets.
Solution: Hugo delivers a hands-free conversational loop—transcribing spoken questions with OpenAI Whisper, resolving locations and imagery through Google Maps/Places/Search APIs, and replying with natural synthesized speech via ElevenLabs.
Architecture Summary: Split into dedicated React frontend (`drbearcub/hugo`) and Python/Node backend (`FWQ1234/voice_view_backend`) services coordinating voice I/O and map state.
Implementation Details:
- Uses OpenAI Whisper for speech-to-text transcription of natural spoken travel queries.
- Uses the ElevenLabs API for expressive text-to-speech tour narration and conversational responses.
- Queries Google Maps API and Google Places API for route planning, location context, and landmark discovery.
- Integrates Google Custom Search Engine ID to fetch relevant visual imagery alongside spoken descriptions.
- Built the web client with React (Create React App) communicating with a dedicated backend repository (`FWQ1234/voice_view_backend`).
Key Features:
- Hands-free voice-in, voice-out travel guidance
- Dynamic route planning and landmark lookup via Google Places
- Contextual visual lookup paired with audio narration
- Clean separation between voice/map backend and React frontend
Technologies:
- ElevenLabs API
- OpenAI Whisper
- Google Maps API
- Google Places API
- Google Custom Search
- React
- Python
Innovation: Coordinating low-friction voice I/O with synchronized map and image lookups creates an intuitive "audio-first" navigation experience instead of a text-heavy chatbot.
Technical Takeaways:
- Decoupling speech transcription, tool/map lookup, and TTS synthesis into a dedicated backend service simplifies rapid iteration during short hackathons.
- Pairing concise spoken responses with map pins and fetched photos balances eyes-free convenience with visual confirmation.""",
        ),
        RawProjectData(
            raw_id="solana-radar-2024:reflect",
            title="Reflect",
            hackathon_name="Solana Radar Hackathon",
            year=2024,
            award="Grand Champion",
            award_tier="grand_prize",
            original_url="https://solana.com/news/solana-radar-winners",
            github_url=None,
            demo_url=None,
            technologies_hint=[
                "Solana",
                "Liquid Staking Tokens",
                "Drift Protocol",
                "Perpetual Futures",
                "Delta-Neutral Hedging",
                "USDC+",
                "Stablecoin Protocol",
            ],
            source=SourceInfo(
                source_name="solana_and_blockworks_via_dripston",
                source_url=DIRECTORY_SOURCE_URL,
                license_note="Facts verified against Solana official Radar winners announcement and Blockworks technical coverage.",
            ),
            raw_text="""Subtitle: Solana-native delta-neutral yield-bearing synthetic stablecoin protocol
Overview: Reflect (Reflect Money) is a Solana-native, yield-bearing synthetic stablecoin protocol engineered around a delta-neutral cash-and-carry architecture.
Problem: Traditional dollar stablecoins leave holders uncompensated for native on-chain yield while relying heavily on off-chain banking custodians for treasury backing.
Solution: Reflect enables users to deposit liquid staking tokens (LSTs) or underlying stablecoins to mint yield-bearing "plus" assets (USDC+ / USDT+), capturing staking yield plus perpetual futures funding rates while hedging directional price exposure.
Architecture Summary: A modular DeFi protocol combining Solana LST collateral, perpetual futures hedging on Drift Protocol, and separated risk/developer integration products.
Implementation Details:
- Implements a delta-neutral cash-and-carry trade structure modeled conceptually on synthetic dollar protocols adapted natively for Solana.
- Accepts liquid staking tokens (LSTs) or base stablecoins to mint yield-bearing synthetic assets (USDC+ / USDT+).
- Executes hedging positions via perpetual futures contracts on Drift Protocol to neutralize spot price volatility while capturing funding-rate yield alongside LST staking rewards.
- Organized into modular layers covering Earn (yield generation), Tranches/Protect (risk isolation), Create (one-transaction branded stablecoin deployment), and Build (developer APIs for wallets and neobanks).
Key Features:
- Yield-bearing synthetic stablecoins (USDC+ / USDT+) without off-chain bank custody
- Dual yield source combining LST staking rewards and perpetual funding rates
- Delta-neutral hedging via Drift Protocol perpetuals
- Modular developer APIs and risk-tranching layers
Technologies:
- Solana
- Liquid Staking Tokens
- Drift Protocol
- Perpetual Futures
- Delta-Neutral Hedging
- USDC+
- Stablecoin Protocol
Innovation: Bringing delta-neutral synthetic dollar mechanics natively to Solana's high-throughput perpetual DEX infrastructure unlocks composable, low-fee yield primitives inside on-chain applications.
Technical Takeaways:
- Financial protocol hackathons stand out when they clearly separate core hedging mechanics from modular consumer/developer primitives (Earn, Protect, Create, Build).
- Reusing battle-tested DEX liquidity (Drift Protocol) rather than bootstrapping a bespoke perp engine keeps scope achievable.""",
        ),
    ]
