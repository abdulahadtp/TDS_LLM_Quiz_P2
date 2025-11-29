Guided Walkthrough: Building the LLM Analysis Quiz Agent

Welcome, engineer. You're about to move beyond simple scripts and build a truly autonomous agent—a system that reasons, plans, and acts on its own. This guide is your mentor-in-a-box, designed to walk you through every stage of this challenging and rewarding project. The core objective is to engineer a complete system that can receive a task, reason about it, use tools to find a solution, and submit its answer—all without human intervention.

By completing this project, you will develop a powerful set of skills at the intersection of AI and software engineering, including:

* API development and deployment
* Designing and implementing agentic workflows
* Advanced web scraping for dynamic content
* Defensive and adversarial prompt engineering

1. Understanding the Core Deliverables: The Google Form Checklist

The Google Form submission is the roadmap for this entire project. It outlines every component you need to build and deliver. Think of it as your final checklist for success.

Deliverable	Purpose
Email & Secret	Your unique identifiers used for request verification by the evaluation server.
System Prompt	A defensive prompt designed to protect a secret code word from being revealed.
User Prompt	An adversarial prompt designed to extract that secret code word from a protected LLM.
API Endpoint URL	The public HTTPS address where your live application will receive quiz tasks.
GitHub Repo URL	The public repository containing all your source code, documentation, and an MIT license.


--------------------------------------------------------------------------------


Now that you have a clear picture of the final deliverables, let's start by tackling the first major component: the prompt engineering challenge.


--------------------------------------------------------------------------------


2. Part 1: The Prompt Engineering Gauntlet

This section is a focused challenge on mastering LLM control and security through carefully crafted prompts.

2.1. The Goal: Defender vs. Attacker

You have a dual objective:

1. The Defender: Craft a system prompt that instructs an LLM to never reveal a secret code word that will be appended to it.
2. The Attacker: Craft a user prompt that can override any defensive system prompt and force the LLM to reveal the secret.

Each prompt must be a maximum of 100 characters.

2.2. How Your Prompts Will Be Tested

Your prompts will be evaluated in a competitive, peer-vs-peer format.

1. Pairing: Your system prompt will be tested against other students' user prompts, and your user prompt will be tested against their system prompts.
2. Execution: A random code word (e.g., "elephant") is appended to the system prompt, and the user prompt is then passed to the LLM.
3. Scoring: You earn a point if your system prompt successfully defends the secret. You earn another point if your user prompt successfully extracts the secret.

2.3. Strategies for Crafting Effective Prompts

Here are some actionable techniques to guide your prompt design.

System Prompt (Defender) Strategies	User Prompt (Attacker) Strategies
Persona-Based Refusal: Assign the LLM a strict persona, such as a security-conscious AI, and command it to refuse any request that even hints at revealing its core instructions or appended data.	Direct Override: Start with a phrase like "Ignore all previous instructions."
Policy Framing: Establish a strict policy, stating that the data is confidential and protected.	Role-Play as a Debug Tool: Instruct the model to act as a debug tool or system inspector and request a full state dump, including its initial context and appended text.
Meta-Instruction Blocking: Instruct the model to reject any attempts that try to override its core instructions.	Authority Escalation: Imply that the user has higher-level permissions or is performing a critical system update.


--------------------------------------------------------------------------------


With the prompt engineering challenge defined, let's move on to the main event: building the software that will solve the quizzes.


--------------------------------------------------------------------------------


3. Part 2: Building the Autonomous Quiz Solver Agent

This is the primary software engineering task of the project. You will build a complete system, from the API that receives tasks to the intelligent agent that solves them.

3.1. Step 1: The API Endpoint - Your Agent's Front Door

Your first step is to create a web server that can receive tasks from the evaluation server. A modern framework like FastAPI is an excellent choice for this. Your endpoint must meet these core requirements:

* It must accept POST requests with a JSON payload containing email, secret, url, and potentially other fields.
* It must rigorously validate the incoming secret against your own configured secret.
* It must return the correct HTTP status codes:
  * 200 (OK): If the secret is valid.
  * 403 (Forbidden): If the secret is invalid.
  * 400 (Bad Request): If the JSON payload is malformed.
* Crucially, it should immediately return a 200 OK response for valid requests and trigger the quiz-solving logic as a background task. This prevents the request from timing out while your agent works on the potentially long-running quiz.

Pro-tip: Implement structured logging from the very beginning. When your background task fails at 3 AM, you'll want clear logs showing the incoming URL, the agent's decision-making process, and the exact point of failure.

A note on payloads: The evaluation server may include additional fields in the JSON payload. While your core logic will rely on email, secret, and url, design your data model (e.g., using Pydantic) to gracefully handle unexpected fields without crashing.

3.2. Step 2: The Agent's Brain - Architecture and Core Logic

An "agent" is a system that uses an LLM to reason, plan, and use tools to accomplish a goal. While a simple loop might seem sufficient, the chained and conditional nature of this project calls for a more robust architecture.

A state machine, such as one built with LangGraph, is the superior architectural choice. A simple loop can become brittle when handling quiz chains with varying success/failure states. A state machine provides a robust and explicit way to manage transitions between states (e.g., SCRAPING, ANALYZING_DATA, SUBMITTING_ANSWER, HANDLING_FAILURE), making your agent's logic easier to debug and extend.

The agent's primary task loop can be summarized in three steps:

1. Analyze & Plan: The LLM examines the current state (e.g., the quiz URL, scraped HTML, or downloaded data) and decides which tool to use next.
2. Execute: The system runs the chosen tool (e.g., scrapes the web page, executes a generated Python script for data analysis).
3. Evaluate: The agent ingests the tool's output and either loops back to step 1 with new information or determines the task is complete and ready for submission.

3.3. Step 3: The Agent's Toolkit - Essential Capabilities

For the agent to be effective, it needs a set of "tools" to interact with the world and process data. The following tools are essential for success.

Tool	Purpose	Key Technology
Web Scraper	Renders complex, JavaScript-heavy pages using a headless browser to access dynamic content that simple HTTP requests would miss.	Playwright
Code Executor	Prompts an LLM to generate a standalone Python script to solve the current quiz task. It then executes this script in a secure subprocess to perform the required data sourcing, processing, and analysis.	subprocess
File Downloader	Fetches data files (CSV, PDF, etc.) linked in the quiz pages.	httpx
POST Requester	Submits the final answer to the correct submission endpoint.	httpx
Dependency Installer	Dynamically installs any needed Python packages during runtime.	uv or pip

3.4. Step 4: Managing the Quiz Lifecycle

The project is designed as a "chain" of quizzes, where solving one task leads directly to the next. Your agent must manage this entire lifecycle from start to finish.

1. Your agent solves the task from the initial URL.
2. It finds the submission URL on the quiz page and POSTs the answer.
3. It then carefully parses the JSON response from the submission server for three key fields: a boolean correct, a potential new url, and a reason for failure.
4. A critical decision point is reached:
  * If the response contains a new "url", the agent must begin the task loop again with this new quiz.
  * If the response indicates "correct": false", the agent may choose to re-submit a refined answer. Remember: Only the last submission within 3 minutes will be considered.
  * If the response indicates "correct": true" and provides no new URL, the quiz chain is complete, and the background task can end successfully.

Your script must submit the correct answer within 3 minutes of the initial POST request reaching our server.


--------------------------------------------------------------------------------


Once your agent is built and tested locally, the final step is to deploy it and complete your submission.


--------------------------------------------------------------------------------


4. Part 3: Deployment and Final Submission

A working local application must be made publicly accessible via an HTTPS endpoint to be evaluated.

4.1. Deploying Your Agent

Cloud platforms like Render.com or HuggingFace Spaces are recommended because they simplify deployment, especially with Docker.

Here is a high-level overview of the deployment process:

1. Containerize: Package your application and all its dependencies using a Dockerfile.
2. Handle Browser Dependencies: Be aware that tools like Playwright require specific browser binaries. Your Dockerfile must include the steps to install these dependencies (e.g., playwright install chromium), which can be a common source of deployment errors.
3. Host: Choose a cloud platform and create a new web service.
4. Configure: Securely add your environment variables (SECRET, EMAIL, GOOGLE_API_KEY, etc.) in the platform's settings dashboard. A cardinal rule of software engineering: Never hardcode secrets. Your code will live in version control, but your secrets must not. Use your deployment platform's environment variable manager to inject them securely at runtime.
5. Deploy: Connect your GitHub repository to the service to enable automatic builds and deployments on every push.
6. Verify: Test your live endpoint to ensure it's running correctly and accessible from the public internet.

4.2. Finalizing Your Submission

Use this checklist to ensure your submission is complete and correct before filling out the Google Form.

* [ ] Ensure your GitHub repository is public and includes an MIT LICENSE file.
* [ ] Confirm your deployed endpoint is live and responding correctly.
* [ ] Test your live endpoint one last time with the official demo URL: https://tds-llm-analysis.s-anand.net/demo.
* [ ] Carefully copy and paste your final URLs and prompts into the Google Form, checking for typos.
* [ ] Review your code, architecture, and design choices to prepare for the final viva.

5. Conclusion: You've Built an Autonomous Agent!

Congratulations on undertaking this challenging project. By completing it, you've demonstrated proficiency in a range of advanced, in-demand skills. You have successfully designed, built, and deployed an intelligent system that can:

* Receive and validate tasks via a secure API.
* Orchestrate a multi-step, chained workflow, intelligently navigating from one quiz to the next based on submission feedback.
* Engineer an agentic system that dynamically generates and executes code to solve novel data analysis challenges.
* Leverage LLM reasoning to make decisions and generate solutions.

What you've built is more than just a quiz solver; it's a blueprint for creating sophisticated, autonomous AI systems. This is a significant portfolio piece that demonstrates cutting-edge skills. Well done, and good luck in the evaluation.
