# Problem and solution

| Problem | Solution |
| --- | --- |
| The current project covers only Sikkim | All 25 High Courts from one public dataset |
| People remember a name, not court or year | Name-first search; court and year optional |
| First search must be fast | Slim index loaded before launch |
| Full data and PDFs are very large | Details fetched when needed; PDFs stay on S3 |
| Spelling mistakes | Trigram search as a fallback |
| Long judgments | Summaries and answers with page numbers |
