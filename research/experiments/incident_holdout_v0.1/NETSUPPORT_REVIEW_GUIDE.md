# NetSupport source review

Open the publisher link in `review.json`. Find the Case Summary paragraph that mentions the firewall change, remote execution, a specific payload run and a scheduled task. Use surrounding paragraphs if they help identify the actions. The task concerns what the report establishes about these descriptions. Work independently before reading the project interpretation or other returns.

Edit only `prior_exposure`, `decision`, `locator` and `rationale`. Set `prior_exposure` to `YES` if you have seen the project's interpretation of this case, `NO` if you have not, or `UNSURE`.

- For ordering rows `O1` and `O2`, use `BEFORE` if the first named action precedes the second or `AFTER` for the reverse. An explicit temporal phrase or timestamp can establish an order. The order in which descriptions appear on the page is insufficient by itself.
- For identity row `I1`, use `SAME` when the report establishes one concrete execution or `DISTINCT` when it establishes separate executions. Shared terminology alone is insufficient. If the first description summarizes multiple executions, explain which boundaries the text supports.
- For any row, use `NOT_ESTABLISHED` when you have assessed the evidence and it establishes neither named outcome. Use `UNCERTAIN` when you cannot settle the judgment. Leave resources you could not assess as unquoted `null`.
- Give a short rationale for every decision. For a directional or identity judgment, identify the source heading and relevant phrase or paragraph in `locator`. Paraphrase your reading in the rationale. Include any evidence for a competing reading.

Return the completed JSON and, if available, the publisher HTML snapshot you read. Keep your original first pass. The form uses fixed action descriptions. You can note unclear boundaries, alternate events or other evidence in the rationale.
