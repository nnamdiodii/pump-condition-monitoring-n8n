# Pre-publication checklist

- [ ] Keep the original, unredacted n8n JSON **private**.
- [ ] Use only the **two redacted** demonstration templates in `workflows/`: `pump_monitoring_public_demo.json` and `pump_monitoring_error_handler_public_demo.json`.
- [ ] Inspect each screenshot for names, personal emails, instance URLs, tokens and customer/company identifiers.
- [ ] Ensure test data contain no live plant or personal records.
- [ ] State clearly that source measurements are **simulated** and that no AI or predictive model was built.
- [ ] Disclose unverified runtime behavior in the redacted demo and fix/validate the noted template issues before describing it as independently deployable.
- [x] The separately exported Error Handler was sanitized to remove the email address, credential references, instance metadata, workflow ID and webhook ID; its placeholder recipient must be configured after import.
- [ ] Confirm the main workflow’s Error workflow setting points at the imported Error Handler and run one controlled scheduled failure test before claiming the *re-imported* bundle works.
- [ ] Check the project page in GitHub preview for correct image paths and Mermaid rendering.
