# LLM Integration Notes

**Created:** 2026-03-18
**Status:** Active Investigation

## User's LLM Setup

- **GLM (Zhipu AI):** Paid tier account
- **Anthropic:** Paid tier account

## Cost Considerations

Anthropic is very expensive to use. User prefers GLM for test data generation, especially while the pipeline stability is still being validated. Once the pipeline is confirmed stable, Anthropic can be considered for production use.

## The Mystery: GLM 429 Errors

### What's Happening

When running `unfamiliar investigate`, the app receives HTTP 429 (Too Many Requests) errors from GLM's API, even though:

1. User has a **paid GLM tier**
2. User uses GLM agents for coding tasks regularly
3. User has **never hit rate limits** when using GLM for agentic coding
4. The calls made by `unfamiliar` are **not larger or more frequent** than agentic coding calls

### Why This Doesn't Make Sense

Agentic coding sessions involve:
- Long-running conversations
- Multiple tool uses per message
- Large context windows
- Frequent back-and-forth requests

In contrast, `unfamiliar investigate` makes:
- One briefing call (~4000 tokens)
- Then mission generation calls (one per category)

If agentic coding works fine, `unfamiliar` should work fine too.

### Possible Causes

1. **GLM bug/outage** - GLM may be returning 429 erroneously during certain conditions
	1. User note: this is unlikely because the 429 error is hit consistently during all testing over multiple days in the past week.
2. **Different API endpoints** - Agentic coding might use different endpoints with different rate limits
3. **Request format issue** - Something about how LangChain formats requests to GLM might trigger a different code path
4. **Account-level issue** - Something specific to the user's account configuration
	1. Further context: user has generated a separate API key to use with unfamiliar. It does not work, nor does using the same API key used for agentic coding. The API key for agentic coding continues to work. 
5. **App-level bug** - The app might be making more calls than expected (e.g., retries counting against limits)

### Diagnostic Information Added

As of 2026-03-18, the retry logic now logs:
- Rate limit headers from 429 responses (`Retry-After`, `X-RateLimit-Reset`, etc.)
- Response body from failed requests

This should help identify what GLM is actually saying when it returns 429.

### Next Steps for Investigation

1. **Check GLM dashboard** - https://open.bigmodel.cn/ for usage stats during 429 errors
2. **Compare request formats** - Look at what agentic coding tools send vs. what LangChain sends
3. **Test with different model** - Try `glm-4` instead of `glm-4-flash` to see if behavior differs
4. **Add request logging** - Log the actual HTTP request being sent to GLM
5. **Investigate other provider-agnostic applications** - Open Code (CLI application) is language-agnostic, as is Claude Code. If these tools can use any provider, unfamiliar should be able to as well if it implements similar patterns


### Current Best Theory (2026-03-18)

Phase 14 switched from JWT auth (`ChatZhipuAI`) to Bearer auth (`ChatOpenAI` via `init_chat_model`). This is confirmed working — the traceback now goes through `langchain_openai`, not `langchain_community/zhipuai`.

**But the 429 persists.** New clue from the post-phase-14 traceback:

```
langchain_openai/chat_models/base.py:1464
    raw_response = self.root_client.chat.completions.with_raw_response.parse(**payload)
```

This is the **OpenAI Structured Outputs API** — `response_format` with a JSON schema. This is a newer OpenAI API feature, distinct from regular chat completions. GLM likely has **separate rate limit quotas** for it.

Before phase 14, `ChatZhipuAI` was in `_NO_TOOL_CALLING_MODELS`, which forced the **JSON text fallback path** (no tool calling, no `response_format` — just a regular chat completion that parses the text response). Phase 14 removed `ChatZhipuAI` from the denylist, so GLM now uses `with_structured_output(schema)` → Structured Outputs API.

**Key question:** Does GLM rate-limit Structured Outputs differently from regular chat completions?

- Regular chat (agentic coding tools): works fine
- Structured output (`response_format` JSON schema): 429 immediately

This would explain why the same API key works for agentic coding but not for unfamiliar.

**Investigation plan:**
1. Try forcing JSON fallback: temporarily add `"ChatOpenAI"` to `_NO_TOOL_CALLING_MODELS` in `structured.py` and re-run. If 429 stops → structured output quota is the issue.
2. Try correct model name: `UNFAMILIAR_MODEL=glm-4.7-Flash` (from memory, this is the working model name; registry default is `glm-4-flash`)
3. Check GLM dashboard at https://open.bigmodel.cn/ for quota breakdown by API feature

**If structured output is the trigger:** Add `supports_tool_calling: bool = True` to `ProviderConfig`, set it `False` for GLM, and use that flag in `_supports_tool_calling()` in `structured.py`. This lets GLM use the JSON fallback path without affecting other providers.

### Not a Solution

- "Increase retry delays" — Doesn't help if the underlying issue is something else
	- Previous retry delays increased exponentially for a total of 7.5 minute waits, and it still did not reliably generate missions for every category
- "Switch to Anthropic" — Avoids the problem, doesn't solve it
	- I have never tested the pipeline with anthropic because of the expense. If we can get a better idea of the tokens being used when running the pipeline and determine that it's a reasonable amount, I may be willing to try
- "It's a rate limit" — By definition yes, but WHY is the real question
- "It's the JWT auth tier" — Was the leading theory for phase 14, but the 429 persists even with Bearer auth. JWT auth was still worth fixing (it was wrong regardless), but it wasn't the root cause of the 429

## Technical Details

### Current GLM Configuration

```python
# From factory.py
"glm": ProviderConfig("zhipuai", "glm-4-flash", retry_base_delay=2.0)
```

### Retry Behavior

- Max attempts: 5
- Base delay for GLM: 2.0 seconds
- Exponential backoff with jitter: `base * (2 ** (attempt - 1)) * jitter(0.5, 1.5)`
- Actual delays observed: 2.88s, 4.70s, 8.92s, 16.20s
	- Previous delays started at 30s and increased exponentially for 5 iterations. The effect was the same.

### LangChain Integration

**After Phase 14:** The app uses `init_chat_model(model_provider="openai", base_url=...)` via `langchain_openai`'s `ChatOpenAI`:
```python
model = init_chat_model(
    model="glm-4-flash",
    model_provider="openai",
    base_url="https://open.bigmodel.cn/api/paas/v4/",
    api_key=api_key,
    temperature=0.2,
    max_retries=2,
)
```

This uses Bearer auth (`Authorization: Bearer <api_key>`) — same as agentic coding tools.

**Structured output:** Since `ChatZhipuAI` was removed from `_NO_TOOL_CALLING_MODELS`, GLM now uses `with_structured_output(schema)` which sends `response_format` JSON schema (OpenAI Structured Outputs API). This is a newer feature with potentially separate quotas on GLM.

---
## Current Error Messages
Error messages after phase 14 built and bug fixed in retry.py (2026-03-18):
```bash
(.venv) ➜  unfamiliar git:(007-MVP) ✗ python3 -m unfamiliar investigate ~/Documents/source/lifeLevel
Starting investigation for: /home/erinmeaker/Documents/source/lifeLevel
  Checking repository: /home/erinmeaker/Documents/source/lifeLevel
  Campaign directory: /home/erinmeaker/.unfamiliar/campaigns/lifeLevel-1fb492
  Analyzing repository...
  Connecting to LLM provider...
  Generating codebase briefing...
Transient error in LLM call (attempt 1/5). Retrying in 2.99s: Error code: 429 - {'error': {'code': '1302', 'message': '您的账户已达到速率限制，请您控制请求频率'}}
Transient error in LLM call (attempt 2/5). Retrying in 4.45s: Error code: 429 - {'error': {'code': '1302', 'message': '您的账户已达到速率限制，请您控制请求频率'}}
Transient error in LLM call (attempt 3/5). Retrying in 8.30s: Error code: 429 - {'error': {'code': '1302', 'message': '您的账户已达到速率限制，请您控制请求频率'}}
Transient error in LLM call (attempt 4/5). Retrying in 16.08s: Error code: 429 - {'error': {'code': '1302', 'message': '您的账户已达到速率限制，请 您控制请求频率'}}
LLM call failed after 5 attempts: Error code: 429 - {'error': {'code': '1302', 'message': '您的账户已达到速率限制，请您控制请求频率'}}
  Response body: {"error":{"code":"1302","message":"您的账户已达到速率限制，请您控制请求频率"}}
╭─────────────────────────────────────────────────────── Traceback (most recent call last) ───────────────────────────────────────────────────────╮
│ /home/erinmeaker/Documents/source/unfamiliar/src/unfamiliar/llm/briefing/generator.py:121 in generate_briefing                                  │
│                                                                                                                                                 │
│   118 │   │   │   │   )                                                                                                                         │
│   119 │   │   │   return result                                                                                                                 │
│   120 │   │                                                                                                                                     │
│ ❱ 121 │   │   response = with_llm_retry(                                                                                                        │
│   122 │   │   │   invoke_chain, max_attempts=5, provider_name=provider_name                                                                     │
│   123 │   │   )                                                                                                                                 │
│   124                                                                                                                                           │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/src/unfamiliar/llm/retry.py:123 in with_llm_retry                                                  │
│                                                                                                                                                 │
│   120 │                                                                                                                                         │
│   121 │   # All attempts exhausted                                                                                                              │
│   122 │   if last_error is not None:                                                                                                            │
│ ❱ 123 │   │   raise last_error                                                                                                                  │
│   124 │   raise RuntimeError("Unexpected state: no error recorded")                                                                             │
│   125                                                                                                                                           │
│   126                                                                                                                                           │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/src/unfamiliar/llm/retry.py:73 in with_llm_retry                                                   │
│                                                                                                                                                 │
│    70 │                                                                                                                                         │
│    71 │   for attempt in range(1, max_attempts + 1):                                                                                            │
│    72 │   │   try:                                                                                                                              │
│ ❱  73 │   │   │   return fn(*args, **kwargs)                                                                                                    │
│    74 │   │   except Exception as exc:                                                                                                          │
│    75 │   │   │   last_error = exc                                                                                                              │
│    76                                                                                                                                           │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/src/unfamiliar/llm/briefing/generator.py:114 in invoke_chain                                       │
│                                                                                                                                                 │
│   111 │   │   def invoke_chain() -> BriefingResponse:                                                                                           │
│   112 │   │   │   nonlocal attempts                                                                                                             │
│   113 │   │   │   attempts += 1                                                                                                                 │
│ ❱ 114 │   │   │   result = chain.invoke(input_data)                                                                                             │
│   115 │   │   │   if not isinstance(result, BriefingResponse):                                                                                  │
│   116 │   │   │   │   raise TypeError(                                                                                                          │
│   117 │   │   │   │   │   f"Expected BriefingResponse, got {type(result).__name__}"                                                             │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/langchain_core/runnables/base.py:3157 in invoke                 │
│                                                                                                                                                 │
│   3154 │   │   │   │   │   if i == 0:                                                                                                           │
│   3155 │   │   │   │   │   │   input_ = context.run(step.invoke, input_, config, **kwargs)                                                      │
│   3156 │   │   │   │   │   else:                                                                                                                │
│ ❱ 3157 │   │   │   │   │   │   input_ = context.run(step.invoke, input_, config)                                                                │
│   3158 │   │   # finish the root run                                                                                                            │
│   3159 │   │   except BaseException as e:                                                                                                       │
│   3160 │   │   │   run_manager.on_chain_error(e)                                                                                                │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/langchain_core/runnables/base.py:5695 in invoke                 │
│                                                                                                                                                 │
│   5692 │   │   config: RunnableConfig | None = None,                                                                                            │
│   5693 │   │   **kwargs: Any | None,                                                                                                            │
│   5694 │   ) -> Output:                                                                                                                         │
│ ❱ 5695 │   │   return self.bound.invoke(                                                                                                        │
│   5696 │   │   │   input,                                                                                                                       │
│   5697 │   │   │   self._merge_configs(config),                                                                                                 │
│   5698 │   │   │   **{**self.kwargs, **kwargs},                                                                                                 │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/langchain_core/language_models/chat_models.py:402 in invoke     │
│                                                                                                                                                 │
│    399 │   │   │   "AIMessage",                                                                                                                 │
│    400 │   │   │   cast(                                                                                                                        │
│    401 │   │   │   │   "ChatGeneration",                                                                                                        │
│ ❱  402 │   │   │   │   self.generate_prompt(                                                                                                    │
│    403 │   │   │   │   │   [self._convert_input(input)],                                                                                        │
│    404 │   │   │   │   │   stop=stop,                                                                                                           │
│    405 │   │   │   │   │   callbacks=config.get("callbacks"),                                                                                   │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/langchain_core/language_models/chat_models.py:1123 in           │
│ generate_prompt                                                                                                                                 │
│                                                                                                                                                 │
│   1120 │   │   **kwargs: Any,                                                                                                                   │
│   1121 │   ) -> LLMResult:                                                                                                                      │
│   1122 │   │   prompt_messages = [p.to_messages() for p in prompts]                                                                             │
│ ❱ 1123 │   │   return self.generate(prompt_messages, stop=stop, callbacks=callbacks, **kwargs)                                                  │
│   1124 │                                                                                                                                        │
│   1125 │   @override                                                                                                                            │
│   1126 │   async def agenerate_prompt(                                                                                                          │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/langchain_core/language_models/chat_models.py:933 in generate   │
│                                                                                                                                                 │
│    930 │   │   for i, m in enumerate(input_messages):                                                                                           │
│    931 │   │   │   try:                                                                                                                         │
│    932 │   │   │   │   results.append(                                                                                                          │
│ ❱  933 │   │   │   │   │   self._generate_with_cache(                                                                                           │
│    934 │   │   │   │   │   │   m,                                                                                                               │
│    935 │   │   │   │   │   │   stop=stop,                                                                                                       │
│    936 │   │   │   │   │   │   run_manager=run_managers[i] if run_managers else None,                                                           │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/langchain_core/language_models/chat_models.py:1235 in           │
│ _generate_with_cache                                                                                                                            │
│                                                                                                                                                 │
│   1232 │   │   │   │   chunks.append(chunk)                                                                                                     │
│   1233 │   │   │   result = generate_from_stream(iter(chunks))                                                                                  │
│   1234 │   │   elif inspect.signature(self._generate).parameters.get("run_manager"):                                                            │
│ ❱ 1235 │   │   │   result = self._generate(                                                                                                     │
│   1236 │   │   │   │   messages, stop=stop, run_manager=run_manager, **kwargs                                                                   │
│   1237 │   │   │   )                                                                                                                            │
│   1238 │   │   else:                                                                                                                            │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/langchain_openai/chat_models/base.py:1492 in _generate          │
│                                                                                                                                                 │
│   1489 │   │   except openai.BadRequestError as e:                                                                                              │
│   1490 │   │   │   _handle_openai_bad_request(e)                                                                                                │
│   1491 │   │   except openai.APIError as e:                                                                                                     │
│ ❱ 1492 │   │   │   _handle_openai_api_error(e)                                                                                                  │
│   1493 │   │   except Exception as e:                                                                                                           │
│   1494 │   │   │   if raw_response is not None and hasattr(raw_response, "http_response"):                                                      │
│   1495 │   │   │   │   e.response = raw_response.http_response  # type: ignore[attr-defined]                                                    │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/langchain_openai/chat_models/base.py:1464 in _generate          │
│                                                                                                                                                 │
│   1461 │   │   │   if "response_format" in payload:                                                                                             │
│   1462 │   │   │   │   payload.pop("stream")                                                                                                    │
│   1463 │   │   │   │   raw_response = (                                                                                                         │
│ ❱ 1464 │   │   │   │   │   self.root_client.chat.completions.with_raw_response.parse(**payload)                                                 │
│   1465 │   │   │   │   )                                                                                                                        │
│   1466 │   │   │   │   response = raw_response.parse()                                                                                          │
│   1467 │   │   │   elif self._use_responses_api(payload):                                                                                       │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/openai/_legacy_response.py:367 in wrapped                       │
│                                                                                                                                                 │
│   364 │   │                                                                                                                                     │
│   365 │   │   kwargs["extra_headers"] = extra_headers                                                                                           │
│   366 │   │                                                                                                                                     │
│ ❱ 367 │   │   return cast(LegacyAPIResponse[R], func(*args, **kwargs))                                                                          │
│   368 │                                                                                                                                         │
│   369 │   return wrapped                                                                                                                        │
│   370                                                                                                                                           │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/openai/resources/chat/completions/completions.py:191 in parse   │
│                                                                                                                                                 │
│    188 │   │   │   │   input_tools=chat_completion_tools,                                                                                       │
│    189 │   │   │   )                                                                                                                            │
│    190 │   │                                                                                                                                    │
│ ❱  191 │   │   return self._post(                                                                                                               │
│    192 │   │   │   "/chat/completions",                                                                                                         │
│    193 │   │   │   body=maybe_transform(                                                                                                        │
│    194 │   │   │   │   {                                                                                                                        │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/openai/_base_client.py:1297 in post                             │
│                                                                                                                                                 │
│   1294 │   │   opts = FinalRequestOptions.construct(                                                                                            │
│   1295 │   │   │   method="post", url=path, json_data=body, content=content, files=to_httpx_fil                                                 │
│   1296 │   │   )                                                                                                                                │
│ ❱ 1297 │   │   return cast(ResponseT, self.request(cast_to, opts, stream=stream, stream_cls=str                                                 │
│   1298 │                                                                                                                                        │
│   1299 │   def patch(                                                                                                                           │
│   1300 │   │   self,                                                                                                                            │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/.venv/lib/python3.11/site-packages/openai/_base_client.py:1070 in request                          │
│                                                                                                                                                 │
│   1067 │   │   │   │   │   err.response.read()                                                                                                  │
│   1068 │   │   │   │                                                                                                                            │
│   1069 │   │   │   │   log.debug("Re-raising status error")                                                                                     │
│ ❱ 1070 │   │   │   │   raise self._make_status_error_from_response(err.response) from None                                                      │
│   1071 │   │   │                                                                                                                                │
│   1072 │   │   │   break                                                                                                                        │
│   1073                                                                                                                                          │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
RateLimitError: Error code: 429 - {'error': {'code': '1302', 'message': '您的账户已达到速率限制，请您控制请求频率'}}

The above exception was the direct cause of the following exception:

╭─────────────────────────────────────────────────────── Traceback (most recent call last) ───────────────────────────────────────────────────────╮
│ /home/erinmeaker/Documents/source/unfamiliar/src/unfamiliar/cli.py:76 in investigate                                                            │
│                                                                                                                                                 │
│    73 │   typer.secho(f"Starting investigation for: {repo_path}", fg=typer.colors.GREEN)                                                        │
│    74 │                                                                                                                                         │
│    75 │   try:                                                                                                                                  │
│ ❱  76 │   │   campaign = create_campaign(                                                                                                       │
│    77 │   │   │   repo_path=repo_path,                                                                                                          │
│    78 │   │   │   config=config,                                                                                                                │
│    79 │   │   │   progress_callback=progress_callback,                                                                                          │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/src/unfamiliar/campaign/orchestrator.py:109 in create_campaign                                     │
│                                                                                                                                                 │
│   106 │   │   │   │   │   "Campaign INITIALIZING for %s, resuming creation",                                                                    │
│   107 │   │   │   │   │   repo_path,                                                                                                            │
│   108 │   │   │   │   )                                                                                                                         │
│ ❱ 109 │   │   │   │   return _resume_initialization(                                                                                            │
│   110 │   │   │   │   │   db=db,                                                                                                                │
│   111 │   │   │   │   │   campaign=existing,                                                                                                    │
│   112 │   │   │   │   │   repo_path=repo_path,                                                                                                  │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/src/unfamiliar/campaign/orchestrator.py:246 in _resume_initialization                              │
│                                                                                                                                                 │
│   243 │   be smarter about resuming from checkpoints.                                                                                           │
│   244 │   """                                                                                                                                   │
│   245 │   logger.info("Resuming initialization for campaign %d", campaign.id)                                                                   │
│ ❱ 246 │   return _run_initialization(                                                                                                           │
│   247 │   │   db=db,                                                                                                                            │
│   248 │   │   campaign=campaign,                                                                                                                │
│   249 │   │   repo_path=repo_path,                                                                                                              │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/src/unfamiliar/campaign/orchestrator.py:162 in _run_initialization                                 │
│                                                                                                                                                 │
│   159 │                                                                                                                                         │
│   160 │   # Step 3: Generate briefing                                                                                                           │
│   161 │   _notify(progress_callback, "Generating codebase briefing...")                                                                         │
│ ❱ 162 │   briefing_result = generate_briefing(                                                                                                  │
│   163 │   │   analysis=analysis,                                                                                                                │
│   164 │   │   model=model,                                                                                                                      │
│   165 │   │   token_budget=config.token_budget,                                                                                                 │
│                                                                                                                                                 │
│ /home/erinmeaker/Documents/source/unfamiliar/src/unfamiliar/llm/briefing/generator.py:129 in generate_briefing                                  │
│                                                                                                                                                 │
│   126 │   │   logger.error("Briefing generation failed after %d attempts: %s", attempts, exc)                                                   │
│   127 │   │   raise                                                                                                                             │
│   128 │   except Exception as exc:                                                                                                              │
│ ❱ 129 │   │   raise BriefingGenerationError(                                                                                                    │
│   130 │   │   │   f"Failed to generate briefing: {exc}",                                                                                        │
│   131 │   │   │   attempts=attempts,                                                                                                            │
│   132 │   │   ) from exc                                                                                                                        │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
BriefingGenerationError: Failed to generate briefing: Error code: 429 - {'error': {'code': '1302', 'message': 
'您的账户已达到速率限制，请您控制请求频率'}} (after 5 attempt(s))
```

---

## Changelog

### 2026-03-18
- Created document to capture user's context
- Added rate limit header logging to retry logic (introduced `str.append()` bug — see below)
- Fixed `_resume_initialization` missing `campaign_dir` parameter
- **Phase 14 built:** Switched from `ChatZhipuAI` (JWT) to `ChatOpenAI` via `init_chat_model` (Bearer). Confirmed working via traceback — now goes through `langchain_openai`.
- **Bug found and fixed in review:** `retry.py` exhausted-retries branch used `str.append()` — crashes with `AttributeError` on any real HTTP error that has a response body (all GLM 429s). Fixed to `+=`.
- **New theory documented:** 429 may be caused by GLM's separate quota for Structured Outputs API (`response_format`), which is now used since `ChatZhipuAI` was removed from `_NO_TOOL_CALLING_MODELS`. Investigation steps added above.
