# AI Log

## Tools used

- GitHub Copilot: read the supplied task and data, wrote implementation and tests, and ran local validation.
- Official Google AI Studio documentation: checked the current Gemini OpenAI-compatible endpoint and model identifiers for README examples. No model evaluation run has been completed.
- Human tools: TODO (human, add any tools you used).

## Where the AI was wrong or I changed its output

### Dedupe test fixture

- What was produced: a Zoya-style dedupe test.
- What was wrong: the two fixture records accidentally had different dates of birth, so they were different identities under the specified key.
- How it was noticed: the test expected a merge but failed with both records current.
- What I changed: made both fixture records share the same date of birth.

### Delimiter test boundary

- What was produced: a test expecting `</applicant_text>` to be replaced.
- What was wrong: the test placed the delimiter past the 2,000-character truncation boundary, so it was not sent at all.
- How it was noticed: the assertion for `[removed]` failed.
- What I changed: moved the delimiter inside the sent portion and retained trailing text to check truncation too.

### Offline pipeline result slots

- What was produced: the first pipeline implementation assigned the first N result slots to LLM work even when offline mode was active.
- What was wrong: those slots stayed `None`, and the pipeline crashed while unpacking drafts.
- How it was noticed: the socket-blocked, full-data pipeline integration test failed.
- What I changed: the offline path now sets the LLM draft count to zero and drafts every record locally.

### Detail template expression

- What was produced: an unused Jinja sum expression for the failed-rule count.
- What was wrong: it attempted to add dictionaries to an integer and broke detail pages.
- How it was noticed: the Flask test client raised a template error on the decline validation page.
- What I changed: removed the expression; the actual count is computed with a small namespace loop.

### Defensive rules and area mapping

- What was produced: the first availability loop assumed every `day` value was a string, and the sanitizer assumed the model would return area IDs.
- What was wrong: an integer day raised an exception, while a model returning the requested area name lost a valid suggestion.
- How it was noticed: added adversarial tests for malformed window types and the prompt's area-name-only contract.
- What I changed: malformed windows are skipped and an all-unusable set becomes `unclear`; requested area names are mapped back to configured IDs.

### Gemini rate limits and response validation

- What was produced: the full hosted run encountered repeated HTTP 429 responses, and one model response contained a non-string staff question.
- What was wrong: the free-tier rate limit was lower than the request pace, and the model did not always follow the requested JSON types.
- How it was noticed: `pipeline_report.md` and `eval.md` list the fallback reasons; invalid content did not enter the drafts.
- What I changed: I kept the retry and offline-fallback behavior, and recorded the actual fallback totals instead of hiding them.

## How I (the human) used AI

TODO (human): write this section in your own words before submitting. Include what you asked the agent to do, what you reviewed, and what you changed yourself.