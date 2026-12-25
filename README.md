# Template Repository

Tool for setting up new projects for a chosen stack. A new project gets shared working rules,
agent skills, linters, and [mise](https://mise.jdx.dev/) tasks, and nothing it does not need.

| Stack | Provides |
| --- | --- |
| `go` | Go toolchain, linters, architecture checks, tests, and skill |
| `phoenix` | Erlang and Elixir, formatting, strict compilation, tests, security audit, and skills for Elixir, Phoenix, Ecto, and LiveView |
| `astro` | Node, pnpm, Biome, type checks, Vitest, build, a start page, and skills for Astro and TypeScript, including scripts |

## Create a Project

1. Install [mise](https://mise.jdx.dev/getting-started.html).
2. On GitHub, choose "Use this template" and clone the new repository.
3. Set it up for your stack:

   ```sh
   mise trust
   mise run init phoenix
   ```

4. Review the result. `.mise/template.toml` lists every file that came from here.
5. Adjust `docs/principles/` to the project, create the application, and run `mise run all`.
   Follow the [Phoenix setup](docs/phoenix.md) or the [Astro setup](docs/astro.md).
6. Commit.

`init` never commits. It refuses to run in this repository and with uncommitted changes.

## Update a Project

```sh
mise run update-template
```

Replaces the files listed under `update` in the project's `.mise/template.toml`, such as
`AGENTS.md`, the `work/` guides, tasks, tool versions, and skills. Files under `keep` are never
touched. Move a line from one list to the other to change that. Review the result with
`git diff`.

## Learn More

- [Development tooling](docs/tooling.md): how this repository works.
- [Stacks](stacks/README.md): what each stack contains.
- [Phoenix setup](docs/phoenix.md): how to create a Phoenix application in a new project.
- [Astro setup](docs/astro.md): how to continue from the Astro start page, and how to use
  TypeScript scripts.
- [Tasks](.mise/tasks/README.md): the tasks every project gets.

## How to use the work folder for agentic development

The `work` folder contains a blueprint for effectively organizing and managing agentic development tasks and workflows.

The main idea is that nothing there is specific to agentic development. The same ideas are applicable to human teams as well. The main difference is that LLMs are significantly faster and therefore need more frequent guidance and oversight.

My flow usually starts with an idea or an assignment. Before I dive into the details, I use `work/studies` and create a prompt that explores the topic and gathers relevant information and insights before moving on to implementation.

The prompt usually contains facts that I already know, information gathered from other repositories, real data, and basically anything that can help the agent understand the context and make informed decisions.

Then I instruct the agent to fill in the gaps with additional research and insights, make recommendations, and propose the next steps for implementation. I especially ask it to put questions and uncertainties, together with recommendations, into a separate file so that I can review and address them systematically.

These questions are important signals that often point to wrong assumptions or gaps in my understanding. This often leads me to discard the study and start again with a revised prompt focused on clarifying assumptions and filling knowledge gaps.

After I am satisfied with the study and the clarified assumptions, I move on to the implementation plan. I instruct the agent to create a detailed plan, breaking the work down into manageable steps and identifying dependencies and potential challenges.

In the last step, I execute the plan, monitor progress, and make adjustments as needed. I often do this manually, one step at a time, briefly reviewing the changes when something unexpected occurs or when I need to provide additional guidance to the agent.

This may look very inefficient at first glance, but it allows for careful oversight and helps ensure that the agent's actions align with the intended plan. Over time, this process helps refine both the agent's performance and my own understanding of the tasks at hand. Also see [Ironies of Automation](https://en.wikipedia.org/wiki/Ironies_of_Automation) for a better understanding of the trade-offs involved in automation and the need for human oversight.

The `issues` and `backlog` folders are used to track known issues and improvements that are not urgent or immediate. They are usually useful as references during the study and planning phases.

## Links

- [HTMX and Go for WebUI](https://www.alexedwards.net/blog/how-i-use-htmx-with-go)
