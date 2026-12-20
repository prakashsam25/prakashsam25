<picture>
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg"/>
  <img src="./assets/hero.svg" alt="Prakash Samanta, Technical Lead and Software Engineer" width="100%"/>
</picture>

<p align="center">
  <samp>
    <a href="https://prakashsam25.github.io">portfolio</a> ·
    <a href="https://github.com/prakashsam25/commerce-frontiers">research notes</a> ·
    <a href="https://github.com/prakashsam25/commerce-frontiers-lab">experiments</a> ·
    <a href="mailto:prakashsamanta365@gmail.com">email</a>
  </samp>
</p>

<br/>

I'm a technical lead and software engineer. I design and build backend services, lead the team
that ships them, and increasingly put AI into the products we build: agents, retrieval, and the
evaluations that decide whether a new version is good enough to release. Most of my days go into
conversational shopping assistants, and lately into a stranger question: what changes when the
buyer is an agent too?

<br/>

### Research notes

Seven working notes on ideas that could reshape commerce. Each one comes with a small experiment
that runs on a laptop with a local model, meant to find out whether the idea deserves a proper study.

| Note | What the first experiment found |
| --- | --- |
| [When your shopping agent haggles with the store's agent](https://github.com/prakashsam25/commerce-frontiers/blob/main/posts/01-agent-to-agent-negotiation.md) | The buyer agent revealed its full budget in every negotiation |
| [The website that builds itself for every shopper](https://github.com/prakashsam25/commerce-frontiers/blob/main/posts/02-generated-storefronts.md) | Generated pages won most comparisons, but the judge was too biased to trust |
| [Know your agent: trust when the buyer is a machine](https://github.com/prakashsam25/commerce-frontiers/blob/main/posts/03-know-your-agent.md) | A mandate checker blocked every rule break, yet manipulated listings got through |
| [Buying before you ask](https://github.com/prakashsam25/commerce-frontiers/blob/main/posts/04-proactive-shopping.md) | Auto-ordering works only for the most regular items |
| [AI hosts that sell around the clock](https://github.com/prakashsam25/commerce-frontiers/blob/main/posts/05-ai-live-stream-sellers.md) | Fast, mostly correct answers, and one confident out-of-stock mistake |
| [Predicting demand for products that don't exist yet](https://github.com/prakashsam25/commerce-frontiers/blob/main/posts/06-demand-for-products-that-do-not-exist.md) | Synthetic shoppers passed sanity checks but hardly disagreed with each other |
| [The shopping agent that works only for you](https://github.com/prakashsam25/commerce-frontiers/blob/main/posts/07-private-on-device-shopping-agents.md) | A private on-device agent respected constraints far better than a store assistant |

Three lessons kept coming back: rules written in a prompt are not enforced, so they belong in code;
code catches rule breaks but not manipulation within the rules; and small models make unreliable judges.

<br/>

### Open source

Fixes and small features I've sent to other projects, kept up to date automatically.

<!-- LIVE:UPSTREAM:START -->
| Project | Change | Status |
| --- | --- | --- |
| [narwhals-dev/narwhals](https://github.com/narwhals-dev/narwhals/pulls?q=author%3Aprakashsam25) | Keep null values in DuckDB unpivot | <sub>merged</sub> |
| [pytest-dev/pyfakefs](https://github.com/pytest-dev/pyfakefs/pulls?q=author%3Aprakashsam25) | Add fake implementations of os.pread and os.pwrite | <sub>merged</sub> |
| [sillsdev/appbuilder-pwa](https://github.com/sillsdev/appbuilder-pwa/pulls?q=author%3Aprakashsam25) | Polyfill `Array.toSorted` for older Safari | <sub>merged</sub> |
| [Nayjest/ai-microcore](https://github.com/Nayjest/ai-microcore/pulls?q=author%3Aprakashsam25) | Repair Gemma JSON key artifacts | <sub>merged</sub> |
| [OWASP/legacy2mcp](https://github.com/OWASP/legacy2mcp/pulls?q=author%3Aprakashsam25) | IBM Db2 LUW, Firebird and SAP SQL Anywhere database dialects | <sub>3 merged</sub> |
| [bitwarden/clients](https://github.com/bitwarden/clients/pulls?q=author%3Aprakashsam25) | Fill the phone number into fields with a tel autocomplete value | <sub>in review</sub> |
| [dask/dask](https://github.com/dask/dask/pulls?q=author%3Aprakashsam25) | Handle missing values when combining Series min/max results | <sub>in review</sub> |
| [huggingface/controlnet_aux](https://github.com/huggingface/controlnet_aux/pulls?q=author%3Aprakashsam25) | Compatibility with the MediaPipe Tasks API | <sub>in review</sub> |
| [Aspian-Alliance/agent-rulebook](https://github.com/Aspian-Alliance/agent-rulebook/pulls?q=author%3Aprakashsam25) | Deterministic Cline rules target | <sub>in review</sub> |
| [scylladb/python-driver](https://github.com/scylladb/python-driver/pulls?q=author%3Aprakashsam25) | Scheduler drains callbacks when the executor rejects work | <sub>in review</sub> |
<!-- LIVE:UPSTREAM:END -->

<br/>

### Toolbox

<samp>Python · TypeScript · SQL · backend services · system design · LLM APIs · LangGraph · MCP · PyTorch · vLLM · Langfuse</samp>
